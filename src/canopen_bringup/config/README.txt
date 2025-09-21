关于波特率 1M：
- ros2_canopen 的 bus.yml 不直接设置带宽；带宽由底层 CAN 接口（如 can0）在 Linux 网络层配置。
- 使用 ip 命令设置示例： ip link set can0 type can bitrate 1000000 ; ip link set up can0

EDS：
- 本包启动脚本默认引用工作区根下的 ZeroErr_Driver_V1.5.eds。
- 也可将 EDS 拷贝到本包的 config/ 下并在 bus.yml 的 defaults.dcf 里写入对应文件名。
