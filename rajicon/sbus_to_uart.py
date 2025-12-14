import serial
import rclpy
from rclpy.node import Node
from std_msgs.msg import Int16MultiArray, Bool
from geometry_msgs.msg import Twist
from rclpy.parameter import Parameter
from rcl_interfaces.msg import SetParametersResult

class SbusHandler(Node):

	def __init__(self):
		super().__init__("sbus_handler_node")
		
		#######################
		### ROS parameters ####
		#######################
		self.declare_parameter('uart', "/dev/ttyAMA0")
		self.declare_parameter('cmd_vel_out', False)
		self.declare_parameter('vx_max', 1.0)
		self.declare_parameter('wz_max', 1.0)
		
		self.uart = self.get_parameter('uart').get_parameter_value().string_value
		self.cmd_vel_out = self.get_parameter('cmd_vel_out').get_parameter_value().bool_value
		self.vx_max = self.get_parameter('vx_max').get_parameter_value().double_value
		self.wz_max = self.get_parameter('wz_max').get_parameter_value().double_value

		self.get_logger().info("Using parameters as below")
		self.get_logger().info("uart: {}".format(self.uart))
		self.get_logger().info("cmd_vel_out: {}".format(self.cmd_vel_out))
		self.get_logger().info("vx_max: {}".format(self.vx_max))
		self.get_logger().info("wz_max: {}".format(self.wz_max))

		##############
		### Serial ###
		##############
		self.ser = serial.Serial(self.uart, 115200)

		self.sbus_min = 368
		self.sbus_max = 1680
		self.sbus_mid = 1024
		self.sbus_db = 20
		self.sbus_max_db = self.sbus_mid + self.sbus_db
		self.sbus_min_db = self.sbus_mid - self.sbus_db

		###############
		### Pub/Sub ###
		###############
		qos = rclpy.qos.QoSProfile(reliability=rclpy.qos.ReliabilityPolicy.BEST_EFFORT, \
											history=rclpy.qos.HistoryPolicy.KEEP_LAST, \
											depth=1)
		
		self.sbus_ch_pub = self.create_publisher(Int16MultiArray, "/sbus/ch", qos_profile=qos)
		self.sbus_fs_pub = self.create_publisher(Bool, "/sbus/fs", qos_profile=qos)

		if self.cmd_vel_out:
			self.cmd_vel_pub = self.create_publisher(Twist, "/cmd_vel", 10)

		self.timer = self.create_timer(0.01, self.timer_callback)

	####################
	### Math helpers ###
	####################
	def map_with_limit(self, val, in_min, in_max, out_min, out_max):

		m = (out_max - out_min)/(in_max - in_min)
		out = m*(val - in_min) + out_min

		if out_min > out_max:
			if out > out_min:
				out = out_min
			elif out < out_max:
				out = out_max
			else:
				pass
		elif out_max > out_min:
			if out > out_max:
				out = out_max
			elif out < out_min:
				out = out_min
			else:
				pass
		else:
			pass

		return out
	
	############
	### Loop ###
	############
	def timer_callback(self):

		raw =  self.ser.read(35)

		ch = []
		for i in range(16):
			val = (raw[(2*i) + 1] << 8) | (raw[(2*i) + 2])
			ch.append(val)

		sbus_fs = raw[33]
		if sbus_fs != 0:
			sbus_fs_msg = Bool()
			sbus_fs_msg.data = True
		else:
			sbus_fs_msg = Bool()
			sbus_fs_msg.data = False


		sbus_ch_msg = Int16MultiArray()
		sbus_ch_msg.data = ch
		self.sbus_ch_pub.publish(sbus_ch_msg)
		self.sbus_fs_pub.publish(sbus_fs_msg)

		if self.cmd_vel_out:
			if ch[1] > self.sbus_max_db:
				vx = self.map_with_limit(ch[1], self.sbus_max_db, self.sbus_max, 0.0, 1.0)
			elif ch[1] < self.sbus_min_db:
				vx = self.map_with_limit(ch[1], self.sbus_min, self.sbus_min_db, -1.0, 0.0)
			else:
				vx = 0.0

			if ch[0] > self.sbus_max_db:
				wz = self.map_with_limit(ch[0], self.sbus_max_db, self.sbus_max, 0.0, -1.0)
			elif ch[0] < self.sbus_min_db:
				wz = self.map_with_limit(ch[0], self.sbus_min, self.sbus_min_db, 1.0, 0.0)
			else:
				wz = 0.0

			if sbus_fs != 0:
				vx = 0.0
				wz = 0.0

			cmd_vel_msg = Twist()
			cmd_vel_msg.linear.x = vx
			cmd_vel_msg.angular.z = wz
			self.cmd_vel_pub.publish(cmd_vel_msg)

			self.get_logger().info("ch1: {:4d} ch2: {:4d} ch7: {:4d} ch8: {:4d} ch9: {:4d} vx: {:3.1f} wz: {:3.1f}".format(\
				ch[0], ch[1], ch[6], ch[7], ch[8], vx, wz))

def main(args= None):
	rclpy.init(args=None)
	node = SbusHandler()
	rclpy.spin(node)
	node.destroy_node()
	rclpy.shutdown()

if __name__ == "__main__":

	main()