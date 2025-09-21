import rclpy
from rclpy.node import Node
from canopen_interfaces.srv import COWrite

# 简单示例：将 402 模式设为 PP(1)，写目标位置，然后触发运动
# 注意：此示例按 SDO 方式操作，实际使用中也可通过 RPDO/命令接口完成

class PPSender(Node):
    def __init__(self):
        super().__init__('pp_set_target_node')
        self.declare_parameter('node_ns', '/zeroerr/zeroerr_motor')
        self.declare_parameter('target_pos', 0)
        self.declare_parameter('controlword', 0x003F)  # 典型 PP 启动序列（仅示例）

        ns = self.get_parameter('node_ns').get_parameter_value().string_value
        self.target = self.get_parameter('target_pos').get_parameter_value().integer_value
        self.ctrl = self.get_parameter('controlword').get_parameter_value().integer_value

        self.cli = self.create_client(COWrite, f"{ns}/sdo_write")
        while not self.cli.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('等待 sdo_write 服务可用...')

        self.timer = self.create_timer(0.5, self.run_once)
        self.done = False

    def run_once(self):
        if self.done:
            return
        self.done = True
        # 1) 设为 PP 模式 0x6060=1
        self._sdo_write(0x6060, 0, 1, 'UNSIGNED8')
        # 2) 设置 Profile 速度/加减速，可按需修改
        self._sdo_write(0x6081, 0, 10000, 'UNSIGNED32')
        self._sdo_write(0x6083, 0, 1000, 'UNSIGNED32')
        self._sdo_write(0x6084, 0, 1000, 'UNSIGNED32')
        # 3) 目标位置
        self._sdo_write(0x607A, 0, self.target & 0xFFFFFFFF, 'INTEGER32')
        # 4) 控制字触发
        self._sdo_write(0x6040, 0, self.ctrl & 0xFFFF, 'UNSIGNED16')
        self.get_logger().info('已发送 PP 目标与控制字，节点可开始运动')

    def _sdo_write(self, index, subindex, value, vtype):
        req = COWrite.Request()
        req.index = index
        req.subindex = subindex
        # canopen_interfaces/COWrite 要求 data 为十六进制字符串，或借助类型字段解析
        # 这里让 ros2_canopen 解析类型
        req.type = vtype
        # data 是字符串，十进制写入时直接 str(value) 也可；更通用用十六进制
        if isinstance(value, int):
            req.data = str(value)
        else:
            req.data = value
        fut = self.cli.call_async(req)
        rclpy.spin_until_future_complete(self, fut, timeout_sec=2.0)
        if fut.result() is None or not fut.result().success:
            self.get_logger().warn(f"SDO 写入失败: index=0x{index:04X} sub={subindex} value={value}")


def main():
    rclpy.init()
    node = PPSender()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()

