# canopen_bringup

使用 ros2_canopen 驱动 ZeroErr 电机（节点 ID 0x04）在 CiA402 轮廓位置（PP）模式下运行的最小示例。

## 结构

- config/bus.yml: CANopen 总线配置（master + 从站映射/SDO 等）
- launch/motor_pp.launch.py: 启动 canopen_core 通用设备容器
- ZeroErr_Driver_V1.5.eds: EDS 文件（从工作区根复制安装到 share）

## 前置：准备物理 CAN 接口 (1 Mbps)

以下以 can0 为例（需要 root）：

```bash
sudo ip link set can0 down || true
sudo ip link set can0 type can bitrate 1000000
sudo ip link set can0 up
ip -details -statistics link show can0 | grep -E "bitrate|state"
```

如果使用虚拟网络做联调：

```bash
sudo modprobe vcan
sudo ip link add dev vcan0 type vcan
sudo ip link set vcan0 up
```

（注意：vcan 无波特率概念，只用于本机自测。）

## 构建

工作区在 `~/workspace/canopen_test_ws`：

```bash
cd ~/workspace/canopen_test_ws
source /opt/ros/jazzy/setup.bash
colcon build --packages-select canopen_bringup
source install/setup.bash
```

依赖：需要系统安装 `canopen_master_driver` 包（若未安装，会报找不到 Master 组件或 ament 资源）。可通过 apt 安装：

```bash
sudo apt-get update
sudo apt-get install -y ros-jazzy-canopen-master-driver
```

如遇 `Operation not permitted`（SocketCAN 权限）或 `libdevice_container.so` 找不到，可参考：

```bash
# 赋予 device_container_node 打开 CAN 的能力（避免用 sudo 运行）
sudo setcap cap_net_raw,cap_net_admin+eip /opt/ros/jazzy/lib/canopen_core/device_container_node

# 如果因 setcap 影响了运行时库搜索，确保 /opt/ros/jazzy/lib 在 ldconfig 中：
echo '/opt/ros/jazzy/lib' | sudo tee /etc/ld.so.conf.d/ros2-jazzy-lib.conf >/dev/null
sudo ldconfig
```

## 启动

确保电机上电、节点 ID 已配置为 4，与总线带宽一致。

```bash
ros2 launch canopen_bringup motor_pp.launch.py can_interface_name:=can0
```

启动后将生成以下节点（示例）：

- `/device_container`, `/canopen_master`, `/zeroerr/cia402_device`（名称以 bus.yml 为准）

可通过 ROS2 topic/services 与驱动交互：

- 切换到 PP 模式（0x6060=1）通常由驱动在上电后根据控制流程设置；也可使用 SDO 写入：

```bash
# 将 CiA402 模式设置为 PP(1)（SDO 写）
ros2 service call /zeroerr/zeroerr_motor/sdo_write canopen_interfaces/srv/COWrite "{index: 0x6060, subindex: 0, data: '01', type: 'UNSIGNED8'}"
```

- 写目标位置并启动一次移动：

```bash
# 设置目标位置（单位: encoder ticks）。示例：一圈 524288，移动 1/4 圈
ros2 service call /zeroerr/zeroerr_motor/sdo_write canopen_interfaces/srv/COWrite "{index: 0x607A, subindex: 0, data: '00020000', type: 'INTEGER32'}"
# 控制字触发：
ros2 service call /zeroerr/zeroerr_motor/sdo_write canopen_interfaces/srv/COWrite "{index: 0x6040, subindex: 0, data: '003F', type: 'UNSIGNED16'}"
```

实际接口名/话题以驱动发布为准；也可直接通过 `rpdo` 写入。建议参考 ros2_canopen 文档与 `canopen_tests` 示例。

## 备注

- 编码器 524288：此为机械一圈脉冲数。若需在 PP 模式中换算角度，请自行换算为目标脉冲。
- EDS 中若有相关对象（如 0x608F/0x6093），可按需在 bus.yml 的 defaults.sdo 里重写。
