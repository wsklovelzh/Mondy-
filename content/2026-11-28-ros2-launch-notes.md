---
{
  "title": "ROS 2 launch 文件怎么读怎么改",
  "summary": "把范子琦那篇《ROS2——教你写新版Launch文件》读薄：Node 的常用参数、包路径怎么拿、参数怎么传，以及 LaunchConfiguration 不是字符串那个坑。",
  "kind": "笔记",
  "tags": ["ROS 2", "launch", "读书笔记"],
  "example": false
}
---

> 原文：[ROS2——教你写新版Launch文件](https://www.robotsfan.com/posts/7a5950c4.html)，来自范子琦的博客。下面是读完之后按自己的顺序整理的笔记，代码换成了能直接跑的写法，原文里的占位符保留了它的意图。

## 为什么要有 launch

`ros2 run` 一次只起一个节点。底盘要同时起串口驱动、运动学、里程计、`robot_state_publisher` 时，就是好几个终端、好几条命令，还容易漏掉一个。launch 文件把这些启动动作写进一个脚本，一条 `ros2 launch` 全起来。

ROS 1 的 launch 是 XML；ROS 2 推荐用 Python 写，文件名以 `.launch.py` 结尾。

## 最小骨架

```python
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    talker = Node(
        package='demo_nodes_cpp',
        executable='talker',
        output='screen',
    )
    return LaunchDescription([talker])
```

入口函数固定叫 `generate_launch_description()`，返回一个 `LaunchDescription`；要做的动作按顺序塞进去，launch 就按这个顺序执行。

## Node 的常用参数

| 参数 | 作用 |
| --- | --- |
| `package` / `executable` | 哪个包里的哪个可执行文件，Python 节点写脚本名 |
| `name` | 覆盖节点名，同一个节点起多份时用 |
| `namespace` | 加命名空间，同名节点靠它区分 |
| `parameters` | 参数列表，写成 `[{'use_sim_time': True}]` |
| `arguments` | 传给可执行文件的命令行参数 |
| `remappings` | 话题重映射，`[('节点里的名字', '实际名字')]` |
| `output` | 写 `'screen'` 才会把日志打到终端，默认只进 `~/.ros/log` |

原文示例里的变量名带连字符（`example-node = Node(...)`），照抄会报语法错误——Python 里那是减号，只能写下划线。

## 跑一条 shell 命令

```python
from launch.actions import ExecuteProcess

compile_shader = ExecuteProcess(cmd=['bash', '-c', 'echo hello'], output='screen')
```

启动前要先 source 环境、或者要跑一个跟 ROS 无关的脚本时，用它比硬塞进节点干净；`additional_env` 可以顺手加一个临时环境变量。

## 拿到包路径

最省事的一种：

```python
from ament_index_python.packages import get_package_share_directory

pkg_dir = get_package_share_directory('my_robot_description')
```

想要「路径里带参数」的能力，用 substitution 版：

```python
from launch.substitutions import PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare

urdf = PathJoinSubstitution([FindPackageShare('my_robot_description'), 'urdf', 'robot.urdf'])
```

两者的区别是：前者在 Python 里就已经是一个真实路径，后者还是个占位符，要到 launch 执行时才展开。

## 声明能改的参数

```python
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration

use_sim_time = LaunchConfiguration('use_sim_time')

ld = LaunchDescription([
    DeclareLaunchArgument('use_sim_time', default_value='true', description='用仿真时钟'),
    Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{'use_sim_time': use_sim_time}],
    ),
])
```

命令行覆盖：`ros2 launch my_pkg bringup.launch.py use_sim_time:=false`。

## 嵌套另一个 launch

```python
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource

IncludeLaunchDescription(
    PythonLaunchDescriptionSource(os.path.join(launch_dir, 'sensors.launch.py')),
    launch_arguments={'use_sim_time': use_sim_time}.items(),
)
```

传感器一个 launch、底盘一个 launch、导航一个 launch，顶层只负责组合；改一个不用动别人，这是复用率最高的一招。

## 那个坑：LaunchConfiguration 不是字符串

想读 URDF 填给 `robot_description`，直觉是直接 `open()`：

```python
with open(urdf_path_cfg) as f:   # TypeError: expected str, bytes or os.PathLike
    ...
```

`LaunchConfiguration` 是个 substitution，要等 launch 真正执行时才有值，所以在 `generate_launch_description()` 里拿不到内容。办法是用 `OpaqueFunction` 把这段推迟到运行时，再 `perform(context)` 取值：

```python
from launch.actions import OpaqueFunction

def launch_setup(context, *args, **kwargs):
    urdf_path = LaunchConfiguration('urdf_path').perform(context)
    with open(urdf_path) as f:
        robot_desc = f.read()
    return [Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{'robot_description': robot_desc}],
    )]

ld.add_action(OpaqueFunction(function=launch_setup))
```

原文作者自己也吐槽这写法「极其不优雅，但确实能解决问题」。记住触发条件就行：**只要要把参数当普通 Python 值用**——读文件、拼字符串、算数——都得走这一步。

## 自己记下的三条

1. 改别人的 launch 之前先 `ros2 launch <包> <文件> --show-args`，看清有哪些参数、默认值是什么。
2. 重映射的顺序是「节点里用的名字 → 实际名字」，写反了不会报错，只会看起来「没生效」；拿不准就 `ros2 topic list` 对一下。
3. launch 里尽量不写业务逻辑。读文件这类必须现取值的活，包进 `OpaqueFunction`，别在模块层写。

## 原文与延伸

- [ROS2——教你写新版Launch文件](https://www.robotsfan.com/posts/7a5950c4.html)
- [ROS 2 官方 launch 教程](https://docs.ros.org/en/rolling/Tutorials/Launch-Files/Creating-Launch-Files.html)
