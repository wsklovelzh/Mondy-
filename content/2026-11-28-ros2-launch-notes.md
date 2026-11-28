---
{
  "title": "写 launch 文件时记下的几件事",
  "summary": "给底盘写 launch 的时候照着范子琦那篇教程试，记下了参数、包路径，还有 open() 读 urdf 这个坑。",
  "kind": "笔记",
  "tags": ["ROS 2", "launch"],
  "example": false
}
---

底盘这边一直很烦：串口、里程计、`robot_state_publisher` 各开一个终端，忘了哪个就调半天。想把它们合进一个 launch 文件，照着范子琦的[《ROS2——教你写新版Launch文件》](https://www.robotsfan.com/posts/7a5950c4.html)写了一遍，顺手记几条自己试出来的东西。

## 起节点

```python
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    base = Node(
        package='mecanum_base',
        executable='base_node',
        output='screen',
    )
    return LaunchDescription([base])
```

函数名是固定的，就叫 `generate_launch_description`。里面把要起的节点一个个塞进 `LaunchDescription`，塞的顺序就是启动顺序。

`Node` 里我常改的几个：`package`、`executable`、`name`（同一个节点要起两份时用）、`namespace`、`parameters`、`remappings`、`output`。`output` 不写 `'screen'` 的话，日志只进 `~/.ros/log`，我第一次找日志找了挺久。

另外原文代码里变量名带连字符（`example-node = Node(...)`），照抄会直接语法错误，Python 不认减号，得写成下划线。

## 参数

```python
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration

use_sim_time = LaunchConfiguration('use_sim_time')

ld = LaunchDescription([
    DeclareLaunchArgument('use_sim_time', default_value='true'),
    Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{'use_sim_time': use_sim_time}],
    ),
])
```

`DeclareLaunchArgument` 负责声明和默认值，`LaunchConfiguration` 负责取值。命令行改：`ros2 launch my_pkg bringup.launch.py use_sim_time:=false`。不确定有哪些参数，`--show-args` 能列出来。

## 包路径

最省事的是直接拿字符串：

```python
from ament_index_python.packages import get_package_share_directory

pkg_dir = get_package_share_directory('mecanum_description')
```

要把路径塞进别的 substitution 时，用这一种：

```python
from launch.substitutions import PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare

urdf = PathJoinSubstitution([FindPackageShare('mecanum_description'), 'urdf', 'base.urdf'])
```

两个的区别我当时绕了一会儿：前者在 Python 里就已经是真实路径，后者还是个占位符，要到 launch 跑起来才展开。

## 套别的 launch

```python
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource

IncludeLaunchDescription(
    PythonLaunchDescriptionSource(os.path.join(launch_dir, 'sensors.launch.py')),
    launch_arguments={'use_sim_time': use_sim_time}.items(),
)
```

传感器一个文件、底盘一个、导航一个，顶层只管拼起来。改传感器不用动底盘的。

## open() 读 urdf 那个坑

`robot_state_publisher` 要 `robot_description`，得先把 urdf 读成字符串，所以很自然会写：

```python
with open(urdf_path_cfg) as f:   # TypeError
    ...
```

跑起来才报错，因为 `LaunchConfiguration` 不是字符串，是个占位符。要等 launch 执行时才有值，只能用 `OpaqueFunction` 把这步推到运行时：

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

原文作者说这写法"极其不优雅，但确实能解决问题"，我同意。后来我的习惯是能不在 launch 里读文件就不读，非要读就包一层。

## 参考

- [ROS2——教你写新版Launch文件](https://www.robotsfan.com/posts/7a5950c4.html)
- [ROS 2 官方 launch 教程](https://docs.ros.org/en/rolling/Tutorials/Launch-Files/Creating-Launch-Files.html)
