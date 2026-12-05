---
{
  "title": "从硬编码到 rqt 调参：FishBot 轮速节点改造记录",
  "summary": "把 rotate_wheel.py 里写死的 15/-15 改成两个 ROS 2 参数，用 rqt_reconfigure 实时改；中间被 RViz 的 No tf data 和 Package not found 绊了两下，最后发现一个是 Fixed Frame 选错，一个是 launch 里 robot_state_publisher 被注释了。",
  "kind": "项目",
  "tags": ["ROS 2", "rqt", "参数", "RViz", "FishBot"]
}
---

这段代码是鱼香 ROS 的 FishBot 轮子发布节点。原来的 `main()` 里直接 `node.update_speed([15.0, -15.0])`，速度写死；想改只能改代码再重启。我打算试试 rqt 的动态调参，就把左右轮速度拆成两个参数。

## 1. 先把速度变成参数

原来的节点里，`joint_speeds` 是一个普通列表，`update_speed()` 改它，发布线程读它。参数化的第一步是把这两个值交给 ROS 2 的参数系统：

```python
from rcl_interfaces.msg import FloatingPointRange, ParameterDescriptor

self.declare_parameter(
    'left_wheel_speed', 15.0,
    ParameterDescriptor(
        description='左轮角速度，单位 rad/s；正负改变转向，0 为停止',
        floating_point_range=[
            FloatingPointRange(from_value=-30.0, to_value=30.0, step=0.1)]))
self.declare_parameter(
    'right_wheel_speed', -15.0,
    ParameterDescriptor(
        description='右轮角速度，单位 rad/s；正负改变转向，0 为停止',
        floating_point_range=[
            FloatingPointRange(from_value=-30.0, to_value=30.0, step=0.1)]))
```

`declare_parameter` 会把参数注册到节点上，rqt 才能通过 `list_parameters`、`describe_parameters` 这些服务看到它们。`ParameterDescriptor` 里的 `description` 是给 rqt 看的说明，`floating_point_range` 决定滑条的两端和步长，这里给了 ±30 rad/s、0.1 一格。默认值保持原来的 `15.0` 和 `-15.0`，不调参时行为和原代码一样。

`rcl_interfaces` 在 Humble 里是自带的，但 `package.xml` 里最好补上：

```xml
<exec_depend>rcl_interfaces</exec_depend>
```

## 2. 发布线程每个周期重新读参数

光声明还不够。rqt 改的是参数存储里的值，如果发布线程只在启动时读一次，之后一直用旧变量，滑条拖了也不会动。所以 `get_parameter` 要放在 `while` 循环里面：

```python
def _thread_pub(self):
    last_update_time = time.time()
    while rclpy.ok():
        delta_time = time.time() - last_update_time
        last_update_time = time.time()
        left_speed = self.get_parameter('left_wheel_speed').value
        right_speed = self.get_parameter('right_wheel_speed').value
        self.joint_states.velocity = [left_speed, right_speed]
        self.joint_states.position[0] += delta_time * left_speed
        self.joint_states.position[1] += delta_time * right_speed
        self.joint_states.header.stamp = self.get_clock().now().to_msg()
        self.joint_states_publisher_.publish(self.joint_states)
        self.pub_rate.sleep()
```

这里有两个容易忽略的点。第一，`robot_state_publisher` 是用 `JointState.position` 算轮子转角的，不是用 `velocity`；所以必须把速度对时间积分成位置，光改 `velocity` 的话 RViz 里的轮子不会转。第二，`get_parameter` 每 33 ms 读一次，rqt 改完下一个周期就生效，不需要写参数回调。

原来的 `update_speed()` 和 `main()` 里的 `node.update_speed([15.0, -15.0])` 都删掉了。参数成了唯一的速度来源，避免“参数改了、另一个变量没改”的情况。

## 3. 在 rqt 里改

先启动节点：

```bash
colcon build --packages-select fishbot_description
source install/setup.bash
ros2 run fishbot_description rotate_wheel
```

另开一个终端：

```bash
source /opt/ros/humble/setup.bash
source ~/ROS/chapt8/chapt8_ws/install/setup.bash
ros2 run rqt_reconfigure rqt_reconfigure
```

左侧展开 `/rotate_fishbot_wheel`，下面会有 `left_wheel_speed`、`right_wheel_speed` 和 `use_sim_time`。点前两个，右边会出现滑条或数字框，拖动或输入数值即可。`use_sim_time` 是 rclpy 自动带的，不用管。

也可以先用命令行确认参数在不在：

```bash
ros2 param list /rotate_fishbot_wheel
ros2 param get /rotate_fishbot_wheel left_wheel_speed
ros2 param set /rotate_fishbot_wheel left_wheel_speed 5.0
ros2 param set /rotate_fishbot_wheel right_wheel_speed -- -5.0
```

设负数时要加 `--`，不然 `-5.0` 可能被命令行当成选项。值要写成 `5.0` 而不是 `5`，否则类型对不上 DOUBLE。

调完之后看 `/joint_states`：

```bash
ros2 topic echo /joint_states
```

`velocity` 会变成滑条上的值，`position` 按速度积分。左轮正、右轮负是原地转；两个都正是直行；两个都零就停。这里只是两个轮子的关节在转，车体本身不会在 RViz 里往前走，因为没有人发 `odom → base_footprint` 的位移。

## 4. 卡住的地方：RViz 说没有 TF

参数化本身不复杂，真正耗时间的是 RViz。节点跑起来后，RViz 左下角一直报：

```text
No tf data. Actual error...
```

`Fixed Frame` 是 `map`，点开下拉也只有 `map`，改不了。我一开始以为是轮速代码的问题，把代码改回原来的硬编码版本，结果还是一样。后来查节点列表才发现：

```bash
ros2 node list
# /joint_state_publisher_gui
# /rviz2
# /transform_listener_impl_...
```

没有 `/robot_state_publisher`。再查 TF：

```bash
ros2 topic echo /tf_static --once
```

提示 `topic [/tf_static] does not appear to be published yet`。这时才回到 launch 文件，发现这一行被注释了：

```python
# ld.add_action(robot_state_publisher_node)
```

取消注释，重新 `colcon build`，再 launch，TF 就有了，`Fixed Frame` 里也出现了 `base_footprint`。

这里要分清两个节点的事：

- `joint_state_publisher_gui` 只发 `/joint_states`，也就是关节角；
- `robot_state_publisher` 才负责把 URDF 和关节角变成 `/tf`、`/tf_static`，RViz 靠它把每个 link 画到正确的位置。

`map` 是 RViz 的默认固定坐标系，URDF 里根本没有 `map`。URDF 的根是 `base_footprint`，所以 Fixed Frame 要选 `base_footprint`（或者 `base_link`）。如果以后加了里程计，才会出现 `map → odom → base_footprint` 这条链。

中间还碰到一次 `Package 'fishbot_description' not found`。原因是新开的终端没有 source 工作空间：

```bash
source /opt/ros/humble/setup.bash
source ~/ROS/chapt8/chapt8_ws/install/setup.bash
```

`source` 只对当前终端有效。另外，`ros2 run` 跑的是 `install/` 里的副本，改完 `src/` 里的代码或 launch 文件，要重新 `colcon build --packages-select fishbot_description`，否则跑的还是旧的。

还有一个很隐蔽的坑：我这边 Windows 工作区和虚拟机里的 `~/ROS/chapt8/chapt8_ws` 是两份文件。一开始改了 Windows 那份，虚拟机里跑的还是旧代码，`ros2 param list` 只有 `use_sim_time`。后来在虚拟机里用 `grep` 确认源码、重新构建，两个参数才出来。改代码之前先确认改的是正在构建的那一份，能省很多时间。

## 5. 整条链路

把这次的东西串起来，大概是：

```text
rqt 拖动滑条
  → 调用 /rotate_fishbot_wheel/set_parameters
  → 节点参数存储更新
  → 发布线程每 33 ms get_parameter
  → JointState.velocity / position
  → 发布 /joint_states
  → robot_state_publisher 结合 URDF 发 /tf、/tf_static
  → RViz 里的轮子转动
```

`rqt_reconfigure` 在 ROS 2 里没有单独的 dynamic_reconfigure 服务，它用的就是标准参数服务。`declare_parameter` 注册参数，`set_parameters` 改值，`get_parameter` 读值，三件事对上就能实时调。

还要注意，这段代码发布的是 `/joint_states`，不是电机指令。RViz 里看到轮子转，是因为 `robot_state_publisher` 把关节角变成了 TF；真实小车上要让底盘动，还需要一个订阅速度指令的驱动节点。两者不是一回事。

## 6. 复现清单

1. `rotate_wheel.py` 里声明两个 DOUBLE 参数，默认 `15.0` / `-15.0`；发布线程每个周期读参数，积分成 `position`。
2. `package.xml` 补 `rcl_interfaces` 的 `exec_depend`。
3. launch 里确认 `ld.add_action(robot_state_publisher_node)` 没被注释；用 `rotate_wheel` 时把 `joint_state_publisher_gui` 注释掉，避免两个节点同时发 `/joint_states`。
4. 构建、source、启动节点和 rqt。
5. RViz 的 Fixed Frame 选 `base_footprint`，Views 里的 Distance 从 10 调到 0.5 左右，不然 0.2 米的小车看起来只是一个小点。

这次最大的收获不是把速度写成参数，而是分清了“谁发关节状态、谁发 TF”。参数化只换掉了速度来源；RViz 能不能显示，取决于 TF 链有没有接上。下一步想给参数加个回调，把超出范围的值挡住，再看看怎么用 odom 让车体真的在 RViz 里走起来。
