---
{
  "title": "ROS 2 基础补课：os、launch、apt 包与 setup.py",
  "summary": "围绕 fishbot_description 的六个问题，串起 Python os、launch 三节点、apt 包来源和 setup.py 的 data_files；保留三段原始代码，并修正 os.system 返回值、FindPackageShare、robot_description 与 glob 递归等容易记错的细节。",
  "kind": "项目",
  "tags": ["ROS 2", "Python", "launch", "setup.py", "URDF", "ament"],
  "example": false
}
---

这篇记录围绕 `fishbot_description` 的显示链路，把六个零散问题整理成一条线：先用 Python 的 `os` 处理路径、环境和进程，再看 launch 文件怎样拉起三个节点，接着确认 apt 装进来的到底是什么，最后回到 `setup.py`，解释为什么 launch 文件和 URDF 必须被装进 `share` 目录。三段原始代码保持原样；代码之外的说明按当前 ROS 2 Humble 的语义校正，避免把「能编译」误当成「能运行」。

下面的 ROS 命令是复现清单，不是运行记录。真正是否跑通，要以 Ubuntu + Humble 环境里的实际输出为准。

## 1. os 库：Python 与操作系统之间的接口

`os` 是 **operating system** 的缩写，中文是「操作系统」。Python 官方文档把它写成 *os — Miscellaneous operating system interfaces*，直译是「杂项操作系统接口」。`import os` 导入的是操作操作系统的一组函数，跟「open source」或「object system」没有关系。`os.path` 看起来像一个独立库，其实是 `os` 的子模块：Windows 上由 `ntpath` 实现，Linux/macOS 上由 `posixpath` 实现，写代码时一般不用关心这个区别。

在 ROS 2 的 Python 节点里，`os` 最常出现在四类事情上。

### 路径处理

```python
import os

os.path.join("share", "demo_python_pkg", "config")
os.path.abspath(".")
os.path.dirname(__file__)
os.path.exists(path)
os.path.expanduser("~/ws")
```

`os.path.join` 用当前平台的分隔符把多个路径组件拼起来。手写 `dir + "/" + file` 在 Windows 上并不是必然失败：Windows 的许多文件 API 和 Python 都接受正斜杠，真正的问题是盘符、分隔符和字符串拼接混在一起后容易出错，也不容易看出路径的层级。写新代码时，最好把每一级作为独立参数传进去：

```python
os.path.join(pkg_share, "urdf", urdf_name)
```

原 launch 代码里写的是 `os.path.join(pkg_share, f'urdf/{urdf_name}')`，它把两级目录塞进了一个字符串。这种写法在多数 Windows/Linux 环境也能工作，但保留它是为了对照原始代码，不是建议新代码照抄。

还有一个容易忽略的规则：`os.path.join("a", "/b")` 的结果是 `/b`，因为后一个参数是绝对路径，前面的部分会被丢掉。不要把绝对路径当作相对组件去拼。

### 目录、文件和进程

```python
os.makedirs("maps/logs", exist_ok=True)  # 建目录，父目录一起建，已存在不报错
os.listdir(".")                          # 列出目录内容
os.remove("a.txt")
os.rename("a", "b")
for root, dirs, files in os.walk("."):   # 递归遍历
    ...
```

读写文件内容不是 `os` 的职责，用 `open()`；`os` 管的是文件层面的增删改名、建目录和遍历。

进程和系统信息方面：

```python
os.getcwd()
os.chdir("..")
os.name          # 'nt' 表示 Windows，'posix' 表示 Linux/macOS
os.cpu_count()
os.system("ros2 topic list")
```

`os.system()` 会阻塞到命令结束，**它是有返回值的**：Unix 上返回经过编码的等待状态，Windows 上返回 shell 给出的退出码，具体含义平台相关。它不适合「拿到 stdout 再解析」这件事，因为命令输出直接进了当前进程的终端，Python 拿不到结构化的字符串。需要捕获输出时用 `subprocess`：

```python
import subprocess

result = subprocess.run(
    ["ros2", "topic", "list"],
    capture_output=True,
    text=True,
    check=False,
)

print(result.returncode)
print(result.stdout)
```

`check=True` 会在非零退出时抛 `CalledProcessError`；不确定命令是否成功时先 `check=False`，再自己判断 `returncode`。这不是说 `os.system` 不能用：跑一条不需要解析输出的命令可以，但要读结果就该换工具。

### 环境变量与路径来源

```python
os.environ["ROS_DOMAIN_ID"]
os.environ["RMW_IMPLEMENTATION"] = "rmw_cyclonedds_cpp"
os.getenv("ROS_DOMAIN_ID", "0")
```

用 `os.environ["X"]` 读取不存在的变量会抛 `KeyError`；`os.getenv("X", "default")` 更适合处理可能没设置的变量。ROS 2 的域 ID、RMW 实现、`AMENT_PREFIX_PATH` 等配置大量走环境变量，launch 里的 `SetEnvironmentVariable` 底层也是在改这些值。

在功能包里读配置文件时，更推荐先拿包的 share 目录，再拼文件名：

```python
import os

from ament_index_python.packages import get_package_share_directory

share = get_package_share_directory("fishbot_description")
config_path = os.path.join(share, "config", "params.yaml")
```

`get_package_share_directory` 返回的仍然是一个路径，后面照样可以用 `os.path.join`。另外，`__file__` 在 `ros2 run` 或安装后的包里通常指向 `install/.../site-packages/...` 的副本，不是 `src/` 里的源文件；按 `dirname(__file__)` 找配置时，配置要么装进 `share`，要么改用 `get_package_share_directory`。

## 2. launch 文件与三个节点

先看原始函数，保留原样：

```python
def generate_launch_description():
    package_name = 'fishbot_description'
    urdf_name = "fishbot_base.urdf"

    ld = LaunchDescription()
    pkg_share = FindPackageShare(package=package_name).find(package_name) 
    urdf_model_path = os.path.join(pkg_share, f'urdf/{urdf_name}')

    robot_state_publisher_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        arguments=[urdf_model_path]
        )

    joint_state_publisher_node = Node(
        package='joint_state_publisher_gui',
        executable='joint_state_publisher_gui',
        name='joint_state_publisher_gui',
        arguments=[urdf_model_path]
        )

    rviz2_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
        )

    ld.add_action(robot_state_publisher_node)
    ld.add_action(joint_state_publisher_node)
    ld.add_action(rviz2_node)

    return ld
```

这是一段 launch 文件的入口函数，不是完整可运行文件：它没有 import，也没有 `if __name__ == '__main__'`。`ros2 launch` 会 import 文件并调用 `generate_launch_description()`，所以函数名不能改；文件名可以叫 `display.launch.py`。要让它在文件里可导入，至少需要这些 import：

```python
import os

from launch import LaunchDescription
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
```

补上 import、把函数放进 `fishbot_description/launch/display.launch.py` 之后，由下面的命令调用：

```bash
ros2 launch fishbot_description display.launch.py
```

直接 `python display.launch.py` 不会启动节点，因为这个函数只是返回一个描述对象，真正的执行者是 `ros2 launch`。

### FindPackageShare 不是这里的主角

`FindPackageShare` 是一个 substitution 类，但这段代码写的是 `FindPackageShare(package=package_name).find(package_name)`：先构造对象，再立刻调用 `.find()`。这个调用会查询 ament 索引并返回字符串路径，内部等价于 `get_package_share_directory('fishbot_description')`，所以在生成 launch description 时就已经解析完成，并不是等到 launch 上下文里才去查包。只有把 `FindPackageShare(...)` 本身作为 Node 参数传入、不调用 `.find()` 时，才由 launch 在运行时执行替换。

这也意味着包必须已经构建并 source 过。`FindPackageShare` 查的是安装后的 share 目录；没有 `colcon build`、没有 source `install/setup.bash`，就会报找不到包。

拼出来的路径是：

```text
<install-prefix>/share/fishbot_description/urdf/fishbot_base.urdf
```

原代码用 `f'urdf/{urdf_name}'` 表示后面两级；在 Windows 上多数文件 API 也接受 `/`，所以它不是必然出错，但把组件分开更清楚，也更符合 `os.path.join` 的用法。

### 三个节点各自做什么

| 顺序 | 节点 | 作用 |
| --- | --- | --- |
| 1 | `robot_state_publisher` | 读取 URDF，订阅 `/joint_states`，做正运动学，把连杆变换发布到 `/tf` 和 `/tf_static` |
| 2 | `joint_state_publisher_gui` | 打开滑条窗口，按固定频率把关节角发到 `/joint_states` |
| 3 | `rviz2` | 订阅 TF 和机器人描述，把模型画出来 |

顺序按原代码的 `add_action` 排列：`joint_state_publisher_gui` 是第二个节点，`rviz2` 是第三个。`add_action` 的顺序只是注册顺序，进程基本是并行启动的，并不保证前一个节点 ready 之后才启动下一个。RViz 可能先打开、TF 后到，这是正常现象；判断是否就绪要看节点和话题，而不是假设启动顺序等于就绪顺序。

三个节点合起来构成一个最小的模型调试环境：URDF 提供模型，`joint_state_publisher_gui` 提供关节角，`robot_state_publisher` 算出 TF，`rviz2` 负责显示。没有实车或驱动时，可以用滑条手动改变关节角。

### arguments 与 robot_description

原代码用：

```python
arguments=[urdf_model_path]
```

把 URDF 文件路径作为位置参数传给 `robot_state_publisher`。在 Humble 里这仍然能用，但它属于**已弃用的兼容回退**：节点会读取这个文件，把它当作 `robot_description`。新代码应优先使用 `robot_description` 参数：

```python
from launch.substitutions import Command
from launch_ros.parameter_descriptions import ParameterValue

robot_description = ParameterValue(
    Command(["xacro ", urdf_model_path]),
    value_type=str,
)

robot_state_publisher_node = Node(
    package="robot_state_publisher",
    executable="robot_state_publisher",
    parameters=[{"robot_description": robot_description}],
)
```

如果文件是纯 URDF，可以把文件内容直接读成字符串再传给 `robot_description`；如果文件是 xacro，就用 `Command` 调 `xacro`，并确保 `xacro` 可执行文件已经安装。`arguments` 是位置参数，会原样拼到命令行后面；`parameters` 是 ROS 参数，两者不是一回事。

原片段没有 import，不能把它当成完整可运行文件；上面的 import 和参数写法是补充说明，不是原始片段的逐字替代。

### 几个实际会踩的坑

- 改了 `src` 里的 URDF 不生效：launch 读的是 `install/share/.../urdf/` 里的副本。重新 `colcon build`，或者构建时加 `--symlink-install`。
- `rviz2` 打开是空的：没有给 `-d xxx.rviz` 时没有现成配置，需要自己 Add → RobotModel，并把 Fixed Frame 设成项目使用的根坐标系（例如 `base_link`）。
- 前两个节点没有 `output='screen'`，日志默认进 `~/.ros/log`，终端看不到；调试时可以加上。
- `arguments` 不是 `parameters`；位置参数只是兼容路径，长期应迁到 `robot_description`。

## 3. apt 装的是什么，来自哪里

原始命令是（为便于阅读拆成多行，变量写法等价）：

```bash
sudo apt install \
  "ros-${ROS_DISTRO}-joint-state-publisher-gui" \
  "ros-${ROS_DISTRO}-robot-state-publisher"
```

`ROS_DISTRO` 是 shell 环境变量。执行 `source /opt/ros/humble/setup.bash` 之后它的值是 `humble`，包名按 `ros-<发行版>-<包名>` 展开：

```bash
source /opt/ros/humble/setup.bash
echo "$ROS_DISTRO"
sudo apt install \
  "ros-${ROS_DISTRO}-joint-state-publisher-gui" \
  "ros-${ROS_DISTRO}-robot-state-publisher"
```

换成 Iron 或 Jazzy 同理，所以官方文档常写变量而不是写死发行版。apt 装的是**已经编译好的二进制包**，不是源码；它们落在 `/opt/ros/humble`，全系统共享，和工作空间里的 `install/` 是两个地方。

- `ros-humble-robot-state-publisher`：对应 launch 里的第一个节点，读 URDF、订阅 `/joint_states`、发布 TF。
- `ros-humble-joint-state-publisher-gui`：对应第二个节点。它实际依赖 `joint-state-publisher` 的发关节角逻辑，再加一个 Qt 图形界面，所以包名带 `-gui`；apt 会把被依赖的包一起装上。
- `ros-humble-rviz2`：对应第三个节点，是单独的包；装 desktop 版时通常已经包含。

验证包是否装好：

```bash
ros2 pkg prefix robot_state_publisher
ros2 pkg prefix joint_state_publisher_gui
ros2 pkg prefix rviz2
```

输出 `/opt/ros/humble` 说明来自系统安装。如果 `ROS_DISTRO` 为空，命令会变成 `ros--...`，apt 报 `Unable to locate package`；先 source，再确认变量有值。apt 源要指向 `packages.ros.org`，装之前先 `sudo apt update`。desktop 版已经包含的包重复安装通常只会提示 `already the newest version`，没有影响；`joint-state-publisher-gui` 经常需要单独补。

想一次补齐工作空间里的依赖，可以用：

```bash
rosdep install --from-paths src --ignore-src -r -y
```

它会读每个包的 `package.xml`，把 `<exec_depend>` 等声明里列的依赖装上。apt 是 Ubuntu/Debian 的包管理器；Windows 原生运行的 ROS 2 安装方式不同，不要照搬这条命令。

### 这些包是谁写的

它们不是项目里自己写的。源码在 ROS 组织的仓库里：`ros/robot_state_publisher`、`ros/joint_state_publisher`（GUI 是这套包的一部分），`rviz2` 则在 `ros2/rviz`。这些仓库通过 ROS 的发布流程打成 apt 包，进入 `packages.ros.org`。

但不要把它简化成「全部由同一个核心团队编写」。ROS 发行版里既有核心维护的包，也有社区或其他维护者贡献、经发布流程打包的包；作者、维护者、支持程度要逐个看 `package.xml`。所谓「官方渠道」描述的是发布和打包渠道，不等于单一作者身份。

许可证也要逐包确认，不能用一句「都是 BSD」覆盖全部：

```bash
ros2 pkg xml robot_state_publisher
```

重点看 `<author>`、`<maintainer>`、`<license>` 和 `<url>`，再对照仓库里的 LICENSE。BSD 类许可通常允许商业使用和再分发，但具体义务（例如保留版权声明）以该包的许可原文为准；不同包可能采用不同许可。能从 apt 安装，不等于可以忽略这些条件。

想改源码，也可以把仓库 clone 到工作空间的 `src/` 下自行编译，overlay 会优先于 `/opt/ros`。不过这些包逻辑稳定，通常不需要动。

## 4. 两份 setup.py 与 data_files

第一份是 `ros2 pkg create` 生成的最小骨架：

```python
from setuptools import find_packages, setup

package_name = 'fishbot_description'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='wsk',
    maintainer_email='3033264885@qq.com',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
        ],
    },
)
```

第二份是课程里改过、增加了 launch 和 urdf 安装项的版本：

```python
from setuptools import setup
from glob import glob
import os

package_name = 'fishbot_description'

setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
        (os.path.join('share', package_name, 'urdf'), glob('urdf/**')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='root',
    maintainer_email='root@todo.todo',
    description='TODO: Package description',
    license='TODO: License declaration',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
        ],
    },
)
```

两份是同一个包的两个阶段。第一份只声明「我是一个 ament 包」所需的最小文件；第二份多了两条 `data_files`，把 `launch/` 和 `urdf/` 也装进 share 目录。

### data_files 的格式

`data_files` 是 setuptools 的安装数据声明，格式固定：

```python
[(目标目录, [源文件列表]), ...]
```

目标目录相对于本包的安装前缀。用 colcon 构建 ament_python 包时，最终会落到 `install/<包名>/share/<包名>/...`。例如：

```python
(os.path.join('share', package_name, 'urdf'), glob('urdf/**'))
```

在平铺的 `urdf/` 下，它会把这一层的文件拷到 `install/fishbot_description/share/fishbot_description/urdf/`。

`os.path.join('share', package_name, 'urdf')` 和写死 `'share/fishbot_description/urdf'` 在结果上等价；前者只是把组件分开，跨平台更清楚。用 `glob(...)` 而不是写死文件名，是为了文件增删时不用每次改 `setup.py`。

### 四条 data_files 对照

| 目标位置（安装前缀下） | 源 | 作用 | 第一份 | 第二份 |
| --- | --- | --- | --- | --- |
| `share/ament_index/resource_index/packages/fishbot_description` | `resource/fishbot_description` | 空标记文件，ament 索引靠它识别包，`ros2 pkg list` 能列出你 | 有 | 有 |
| `share/fishbot_description/package.xml` | `package.xml` | 包清单，`ros2 pkg` 和 rosdep 读取 | 有 | 有 |
| `share/fishbot_description/launch/` | `launch/*.launch.py` | `ros2 launch` 查找 launch 文件的位置 | 无 | 有 |
| `share/fishbot_description/urdf/` | `urdf/**` | launch 里拼出的 URDF 路径 | 无 | 有 |

差别一句话：第一份只把「我是个包」这件事装进去，第二份还把 launch 文件和 URDF 模型一起装进去。

少了后两条会怎样？`colcon build` 仍可能成功，build 和 install 都不报错，但运行时：

- `ros2 launch fishbot_description display.launch.py` 会报找不到 launch 文件，因为 `install/.../share/fishbot_description/launch/` 根本不存在。
- 就算绕过 launch 查找，`robot_state_publisher` 也可能读不到 `urdf/fishbot_base.urdf`，因为 share 下没有这个文件。

这就是「能编译通过」和「能跑起来」是两回事：`setup.py` 只负责装文件，装漏了 colcon 不会替你发现。

### glob 的递归不是自动的

`glob('urdf/**')` 里的 `**` 不是自动递归。Python 的 `glob` 只有在传入 `recursive=True` 时，`**` 才匹配多层目录；不写这个参数时，它的行为和 `*` 类似，只匹配一层，而且会把子目录名本身也匹配进来。

当前 `urdf/` 是平铺的、只有 `fishbot_base.urdf` 时，这条能工作。以后加了 `urdf/meshes/base_link.STL` 这种子目录，它不会把子目录里的文件装进去，还可能把 `meshes` 目录名本身列进去，导致拷贝失败。

如果项目暂时只有顶层 URDF，最清楚的做法是明确只装这一层：

```python
data_files=[
    (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
    (os.path.join('share', package_name, 'urdf'), glob('urdf/*.urdf')),
]
```

如果确实要递归，不能只加 `recursive=True`：它会把目录也匹配进来，而 `data_files` 的目标目录是固定的，子目录结构会被压平。需要过滤文件，并按相对目录分组，例如：

```python
import os
from glob import glob
from pathlib import Path

urdf_root = Path('urdf')
urdf_data = {}

for path in sorted(urdf_root.rglob('*')):
    if not path.is_file():
        continue
    relative_dir = path.parent.relative_to(urdf_root)
    destination = os.path.join('share', package_name, 'urdf', *relative_dir.parts)
    urdf_data.setdefault(destination, []).append(str(path))

data_files=[
    ('share/ament_index/resource_index/packages',
        ['resource/' + package_name]),
    ('share/' + package_name, ['package.xml']),
    (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
    *urdf_data.items(),
]
```

`rglob('*')` 会遍历目录，`is_file()` 把目录过滤掉；`relative_dir.parts` 保留 `meshes/` 这一级，目标目录才不会全被压到 `urdf/` 根下。如果不想引入这段循环，也可以为每个子目录单独写一条 `data_files`，可读性更好。

### packages 与 console_scripts

两份的 `packages` 写法不同：

```python
packages=find_packages(exclude=['test'])
packages=[package_name]
```

`find_packages(exclude=['test'])` 会自动发现项目里的 Python 包（通常是有 `__init__.py` 的目录，排除 `test`）；`packages=[package_name]` 只声明顶层包，不会自动带上子包。两者的差异影响 Python 包和模块是否被安装，不影响 `data_files` 里的 launch、URDF 这类数据文件。

`console_scripts` 为空只说明没有注册命令行入口，**不能证明包里没有可导入的 Python 模块**。模块可以被其他包 import、被 launch 文件 import，或者只作为库使用；是否有 Python 代码要看实际目录结构和 `packages` 配置。就这两份配置而言，不能从空的 `entry_points` 推断出「这个包没有 Python 节点」。

### 另外两个细节

- 第二份的 `maintainer` 是 `root` / `root@todo.todo`，`license` 还是 `TODO: License declaration`，看起来是在别的机器或容器里生成的。不影响运行，但提交前应改成自己的信息，并填写真实许可。
- 默认是拷贝，不是链接。不加 `--symlink-install` 时，改完 `src` 里的 URDF 必须重新 `colcon build`，否则 launch 用的还是 install 里的旧副本。`--symlink-install` 会让部分安装产物指向源文件，但仍以实际 install 目录为准。

## 5. 复现检查清单

以下命令用于 Ubuntu + Humble 环境，按顺序检查环境、构建和运行。它们不是本文的运行记录。

```bash
# 1. 系统 ROS 环境
source /opt/ros/humble/setup.bash
echo "$ROS_DISTRO"
ros2 pkg prefix robot_state_publisher
ros2 pkg prefix joint_state_publisher_gui
ros2 pkg prefix rviz2

# 2. 构建工作空间
colcon build --packages-select fishbot_description
source install/setup.bash
ros2 pkg prefix fishbot_description

# 3. 启动显示链路
ros2 launch fishbot_description display.launch.py

# 4. 另开终端，source 后检查
ros2 node list
ros2 topic list
ros2 topic echo /joint_states --once
ros2 topic echo /tf_static --once
```

检查时重点看：

- `ros2 pkg prefix fishbot_description` 是否指向 `install/fishbot_description`，而不是 `/opt/ros/humble`。
- `ros2 launch` 是否报找不到 launch 文件；如果报错，回查 `setup.py` 的 launch `data_files` 和 install 目录。
- `/joint_states` 是否有消息；没有的话先看 GUI 是否打开、滑条是否动过。
- RViz 是否添加了 RobotModel、Fixed Frame 是否正确、TF 是否已经发布。

需要看频率时可以用 `ros2 topic hz /joint_states`；需要看 TF 树时可以用 `ros2 run tf2_tools view_frames`。这些命令只验证运行状态，不代表构建或代码本身一定正确。

## 6. 容易记错的点

| 容易记错的说法 | 更准确的说法 |
| --- | --- |
| `os.system()` 没有返回值 | 它有平台相关的状态值；不适合捕获输出，要解析结果用 `subprocess` |
| Windows 上所有 `/` 路径都会失败 | 多数文件 API 接受 `/`；问题是混用分隔符和可移植性，新代码用 `os.path.join` 分开传组件 |
| `FindPackageShare` 在这里一定延迟到运行时解析 | 这个显式 `.find()` 调用会立刻查 ament 索引并返回字符串；不调用 `.find()` 时才是替换对象 |
| `robot_state_publisher` 的位置参数是推荐写法 | Humble 仍兼容，但属于已弃用的回退；推荐 `robot_description` 参数 |
| `add_action` 的顺序保证节点按序 ready | 节点异步启动，顺序不保证就绪先后 |
| ROS apt 包都由核心团队编写、许可统一 | 发布渠道不等于单一作者；作者、维护者和许可要逐包看 |
| `glob('urdf/**')` 会递归；加 `recursive=True` 就能解决安装 | 默认不递归；`recursive=True` 还会匹配目录并压平安装路径，需过滤文件、保留相对目录 |
| `console_scripts` 为空说明没有 Python 模块 | 只说明没有注册命令行入口；模块是否存在要看目录和 `packages` 配置 |

## 参考资料

- Python `os` 文档：<https://docs.python.org/3.10/library/os.html>
- `os.system()` 的返回值与限制：<https://docs.python.org/3.10/library/os.html#os.system>
- Python `glob` 的 `recursive` 参数：<https://docs.python.org/3.10/library/glob.html>
- `FindPackageShare` 的 Humble 实现：<https://raw.githubusercontent.com/ros2/launch_ros/humble/launch_ros/launch_ros/substitutions/find_package.py>
- `robot_state_publisher` 的 Humble 源码：<https://raw.githubusercontent.com/ros/robot_state_publisher/humble/src/robot_state_publisher.cpp>
- 用 `robot_state_publisher` 显示 URDF 的教程：<https://docs.ros.org/en/humble/Tutorials/Intermediate/URDF/Using-URDF-with-Robot-State-Publisher-py.html>
- setuptools `data_files` 等关键字：<https://setuptools.pypa.io/en/latest/references/keywords.html>
