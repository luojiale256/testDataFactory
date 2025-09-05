import threading
import time
import random
import queue
from typing import Callable, Any, Dict

#分布式执行电商项目
# ===========================================
# 模拟日志输出（带线程名，方便观察分布式效果）
# ===========================================
def log(message: str):
    thread_name = threading.current_thread().name
    print(f"[{thread_name}] {message}")

# ===========================================
# 模拟消息队列（用 Python 的 queue.Queue 模拟）
# ===========================================
class MockMQ:
    def __init__(self):
        # 消息队列，里面放的是任务（task）
        self.queue = queue.Queue()

    def publish(self, task: Dict[str, Any]):
        """发布任务到消息队列（生产者调用）"""
        log(f"📤 发布任务到 MQ: {task}")
        self.queue.put(task)

    def consume(self) -> Dict[str, Any]:
        """从消息队列消费一个任务（消费者调用）"""
        task = self.queue.get()  # 阻塞直到有任务
        log(f"📥 从 MQ 消费任务: {task}")
        return task

    def task_done(self):
        """告诉队列本任务处理完成（可拓展为确认机制）"""
        self.queue.task_done()

# ===========================================
# 模拟任务执行器（带失败重试机制）
# ===========================================
class TaskExecutor:
    def __init__(self, mq: MockMQ, max_retries: int = 3):
        self.mq = mq
        self.max_retries = max_retries  # 最大重试次数

    def execute_with_retry(self, task: Dict[str, Any]):
        """
        执行任务，并提供失败重试机制
        :param task: 任务字典，包含 action 和相关参数
        """
        task_id = task.get("task_id", "unknown")
        action = task.get("action")
        retries = task.get("retries", 0)

        try:
            log(f"⚙️  尝试执行任务 {task_id}，动作：{action}，重试次数：{retries}")

            # 根据任务类型调用不同的业务处理函数
            if action == "create_order":
                self._create_order(task)
            elif action == "deduct_inventory":
                self._deduct_inventory(task)
            elif action == "send_notification":
                self._send_notification(task)
            else:
                raise Exception(f"未知任务类型: {action}")

            log(f"✅ 任务 {task_id} 执行成功！")

        except Exception as e:
            log(f"❌ 任务 {task_id} 执行失败！原因：{e}")

            retries += 1
            if retries <= self.max_retries:
                log(f"🔄 准备重试任务 {task_id}，第 {retries} 次重试...")
                # 重新放入队列，带上重试次数
                task["retries"] = retries
                self.mq.publish(task)
            else:
                log(f"💥 任务 {task_id} 已达到最大重试次数 {self.max_retries}，放弃执行。")

    def _create_order(self, task: Dict[str, Any]):
        """模拟创建订单（可能失败）"""
        time.sleep(random.uniform(0.1, 0.5))
        if random.random() < 0.2:  # 20% 概率模拟失败
            raise Exception("订单服务宕机，创建失败")
        log(f"📦 创建订单成功：用户 {task.get('user_id')}，商品 {task.get('product_ids')}")

    def _deduct_inventory(self, task: Dict[str, Any]):
        """模拟扣减库存（可能失败）"""
        time.sleep(random.uniform(0.2, 0.6))
        if random.random() < 0.2:  # 20% 概率失败
            raise Exception("库存服务超时，扣减失败")
        log(f"📉 扣减库存成功，商品ID：{task.get('product_id')}")

    def _send_notification(self, task: Dict[str, Any]):
        """模拟发送通知（可能失败）"""
        time.sleep(random.uniform(0.1, 0.3))
        if random.random() < 0.2:  # 20% 概率失败
            raise Exception("通知服务繁忙，发送失败")
        log(f"📩 通知发送成功，用户 {task.get('user_id')}，订单 {task.get('order_id')}")

# ===========================================
# 消费者线程：不断从 MQ 拉取任务并执行（带重试）
# ===========================================
class ConsumerThread(threading.Thread):
    def __init__(self, mq: MockMQ, executor: TaskExecutor):
        super().__init__()
        self.mq = mq
        self.executor = executor
        self.daemon = True  # 设置为守护线程，主线程退出时自动结束
        self.name = "ConsumerThread"

    def run(self):
        log(f"🚀 消费者线程启动：{self.name}")
        while True:
            try:
                task = self.mq.consume()  # 从 MQ 拿一个任务
                self.executor.execute_with_retry(task)  # 执行任务（带重试）
                self.mq.task_done()  # 标记任务完成（可配合 join 使用）
            except Exception as e:
                log(f"🔥 消费者发生未捕获异常：{e}")

# ===========================================
# 生产者：模拟用户下单后，生成各种分布式任务
# ===========================================
class Producer:
    def __init__(self, mq: MockMQ):
        self.mq = mq

    def simulate_order_placement(self, user_id: int, product_ids: list):
        """模拟用户下单后，生成一系列分布式任务，发布到 MQ"""
        log(f"👤 用户 {user_id} 下单，商品：{product_ids}，开始生成任务...")

        # 1. 创建订单任务
        self.mq.publish({
            "task_id": f"order_{user_id}_{int(time.time())}",
            "action": "create_order",
            "user_id": user_id,
            "product_ids": product_ids
        })

        # 2. 扣减每个商品的库存（每个商品一个任务）
        for pid in product_ids:
            self.mq.publish({
                "task_id": f"inventory_{pid}_{int(time.time())}",
                "action": "deduct_inventory",
                "product_id": pid
            })

        # 3. 发送通知任务
        self.mq.publish({
            "task_id": f"notification_{user_id}_{int(time.time())}",
            "action": "send_notification",
            "user_id": user_id,
            "order_id": f"order_{user_id}_{int(time.time())}"
        })

        log(f"✅ 用户 {user_id} 相关任务已全部发布到 MQ")

# ===========================================
# 🧪 主程序入口：模拟一次完整电商分布式任务流程
# ===========================================
if __name__ == "__main__":
    # 创建模拟消息队列
    mq = MockMQ()

    # 创建任务执行器（带上失败重试，最多重试3次）
    executor = TaskExecutor(mq, max_retries=3)

    # 启动消费者线程（可以启动多个，模拟分布式消费）
    consumer = ConsumerThread(mq, executor)
    consumer.start()

    # 模拟：用户下单，触发任务
    producer = Producer(mq)

    # 模拟用户 123 下单，买了商品 [101, 102]
    producer.simulate_order_placement(user_id=123, product_ids=[101, 102])

    # 主线程稍等一会儿，让消费者有时间处理（实际中 MQ 可能一直运行）
    time.sleep(10)
    log("🛑 主线程结束，模拟运行完毕（实际中 MQ 和消费者可一直运行）")