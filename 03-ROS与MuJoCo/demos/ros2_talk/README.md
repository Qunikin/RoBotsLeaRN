# ROS 2 终端通信演示

<a id="toc"></a>
## 目录
- [前置](#pre)
- [编译](#build)
- [两个终端](#run)
- [launch 一次启动](#launch)
- [标准 demo 对照](#standard)
- [排查](#debug)

<a id="pre"></a>
## 前置
- ROS 2 已安装（如 Humble/Jazzy/Kilted）；本仓库环境未安装 ROS 2，所以这里只做了语法检查，运行时需在你的 ROS 环境执行。
- 本包是 `ament_python` 包，使用 `rclpy` 和 `std_msgs`。
- 源码位置：`demos/ros2_talk/src/ros2_talk/`。

<a id="build"></a>
## 编译
```bash
source /opt/ros/jazzy/setup.bash      # 换成你的发行版
cd 03-ROS与MuJoCo/demos/ros2_talk
colcon build --symlink-install --packages-select ros2_talk
source install/setup.bash
```

<a id="run"></a>
## 两个终端
终端 A（在 `ros2_talk` 目录）：

```bash
cd 03-ROS与MuJoCo/demos/ros2_talk
source /opt/ros/jazzy/setup.bash
source install/setup.bash
ros2 run ros2_talk talker
```

终端 B：

```bash
cd 03-ROS与MuJoCo/demos/ros2_talk
source /opt/ros/jazzy/setup.bash
source install/setup.bash
ros2 run ros2_talk listener
ros2 topic echo /chatter      # 第三个终端也可以直接看消息
```

你会每隔 0.5 秒看到 `Publishing: "hello N"` 和 `Received: "hello N"`。

<a id="launch"></a>
## launch 一次启动
```bash
cd 03-ROS与MuJoCo/demos/ros2_talk
source /opt/ros/jazzy/setup.bash
source install/setup.bash
ros2 launch ros2_talk demo.launch.py
```

<a id="standard"></a>
## 标准 demo 对照
不想编译时可以直接用官方样例验证 ROS 安装：

```bash
ros2 run demo_nodes_cpp talker
ros2 run demo_nodes_py listener
```

<a id="debug"></a>
## 排查
| 现象 | 检查 |
| --- | --- |
| `ros2: command not found` | source ROS 的 `setup.bash` |
| 找不到 `ros2_talk` | 是否 `colcon build` 并 source `install/setup.bash` |
| 收发不到 | `ros2 topic list`、`ros2 node list`；检查两终端 ROS_DOMAIN_ID 一致 |
| 二维码/中文乱码 | `std_msgs/String` 本身是 UTF-8；终端编码设为 UTF-8 |
