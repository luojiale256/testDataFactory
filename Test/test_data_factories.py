from abc import ABC, abstractmethod  # 导入抽象基类相关模块
from datetime import datetime, timedelta  # 导入日期时间相关模块
import random  # 导入随机数模块
import string  # 导入字符串处理模块
from typing import Dict, List, Type, Union  # 导入类型注解

# ======================
# 基础数据模型（TestData）
# ======================
class TestData(ABC):  # 定义抽象基类，所有测试数据模型都要继承
    """测试数据基类"""
    #抽象类的标记
    @abstractmethod
    def to_dict(self) -> Dict:  # 抽象方法，要求子类实现转字典方法
        """将数据转换为字典格式"""
        pass  # 占位，不实现

class UserData(TestData):  # 用户数据模型，继承TestData
    """用户测试数据模型"""
    def __init__(self, user_id: int, username: str, email: str, is_active: bool, created_at: datetime):
        self.user_id = user_id  # 用户ID
        self.username = username  # 用户名
        self.email = email  # 邮箱
        self.is_active = is_active  # 是否激活
        self.created_at = created_at  # 创建时间

    def to_dict(self) -> Dict:  # 实现转字典方法
        return {
            "user_id": self.user_id,  # 用户ID
            "username": self.username,  # 用户名
            "email": self.email,  # 邮箱
            "is_active": self.is_active,  # 是否激活
            "created_at": self.created_at.isoformat()  # 创建时间（字符串格式）
        }

class ProductData(TestData):  # 产品数据模型，继承TestData
    """产品测试数据模型"""
    def __init__(self, product_id: int, name: str, price: float, category: str, in_stock: bool):
        self.product_id = product_id  # 产品ID
        self.name = name  # 产品名称
        self.price = price  # 产品价格
        self.category = category  # 产品类别
        self.in_stock = in_stock  # 是否有库存

    def to_dict(self) -> Dict:  # 实现转字典方法
        return {
            "product_id": self.product_id,  # 产品ID
            "name": self.name,  # 产品名称
            "price": self.price,  # 产品价格
            "category": self.category,  # 产品类别
            "in_stock": self.in_stock  # 是否有库存
        }

class OrderData(TestData):  # 订单数据模型，继承TestData
    """订单测试数据模型"""
    def __init__(self, order_id: int, user_id: int, products: List[int], total: float, status: str):
        self.order_id = order_id  # 订单ID
        self.user_id = user_id  # 用户ID
        self.products = products  # 产品ID列表
        self.total = total  # 总价
        self.status = status  # 订单状态

    def to_dict(self) -> Dict:  # 实现转字典方法
        return {
            "order_id": self.order_id,  # 订单ID
            "user_id": self.user_id,  # 用户ID
            "products": self.products,  # 产品ID列表
            "total": self.total,  # 总价
            "status": self.status  # 订单状态
        }

# ======================
# 工厂接口（TestDataFactory）
# ======================

class TestDataFactory(ABC):  # 测试数据工厂抽象基类
    """测试数据工厂接口"""
    @abstractmethod
    def create(self, **kwargs) -> TestData:  # 创建单个测试数据
        """创建测试数据实例"""
        pass  # 占位

    @abstractmethod
    def create_batch(self, count: int, **kwargs) -> List[TestData]:  # 批量创建测试数据
        """批量创建测试数据"""
        pass  # 占位

# ======================
# 具体工厂实现
# ======================

class UserDataFactory(TestDataFactory):  # 用户数据工厂
    """用户测试数据工厂"""
    def create(self, **kwargs) -> UserData:  # 创建单个用户数据
        user_id = kwargs.get('user_id', random.randint(1000, 9999))  # 用户ID，默认随机
        username = kwargs.get('username', self._generate_username())  # 用户名，默认随机生成
        email = kwargs.get('email', f"{username}@example.com")  # 邮箱，默认用用户名拼接
        is_active = kwargs.get('is_active', random.choice([True, False]))  # 是否激活，默认随机
        created_at = kwargs.get('created_at', datetime.now() - timedelta(days=random.randint(0, 365)))  # 创建时间，默认一年内随机

        return UserData(user_id, username, email, is_active, created_at)  # 返回UserData实例

    def create_batch(self, count: int, **kwargs) -> List[UserData]:  # 批量创建用户数据
        return [self.create(**kwargs) for _ in range(count)]  # 返回用户数据列表

    def _generate_username(self) -> str:  # 随机生成用户名
        prefix = random.choice(["user", "client", "customer", "member"])  # 前缀
        suffix = ''.join(random.choices(string.digits, k=4))  # 后缀4位数字
        return f"{prefix}_{suffix}"  # 拼接返回

class ProductDataFactory(TestDataFactory):  # 产品数据工厂
    """产品测试数据工厂"""
    def create(self, **kwargs) -> ProductData:  # 创建单个产品数据
        product_id = kwargs.get('product_id', random.randint(10000, 99999))  # 产品ID，默认随机
        name = kwargs.get('name', self._generate_product_name())  # 产品名称，默认随机生成
        price = kwargs.get('price', round(random.uniform(5.0, 500.0), 2))  # 价格，默认5~500随机
        category = kwargs.get('category', random.choice(["Electronics", "Clothing", "Books", "Home"]))  # 类别，默认随机
        in_stock = kwargs.get('in_stock', random.choice([True, False]))  # 是否有库存，默认随机

        return ProductData(product_id, name, price, category, in_stock)  # 返回ProductData实例

    def create_batch(self, count: int, **kwargs) -> List[ProductData]:  # 批量创建产品数据
        return [self.create(**kwargs) for _ in range(count)]  # 返回产品数据列表

    def _generate_product_name(self) -> str:  # 随机生成产品名称
        adjectives = ["Premium", "Smart", "Eco", "Luxury", "Wireless", "Portable"]  # 形容词
        nouns = ["Phone", "Laptop", "Watch", "Headphones", "Charger", "Speaker"]  # 名词
        return f"{random.choice(adjectives)} {random.choice(nouns)}"  # 拼接返回

class OrderDataFactory(TestDataFactory):  # 订单数据工厂
    """订单测试数据工厂"""
    def __init__(self, user_factory: UserDataFactory, product_factory: ProductDataFactory):
        self.user_factory = user_factory  # 用户工厂依赖
        self.product_factory = product_factory  # 产品工厂依赖

    def create(self, **kwargs) -> OrderData:  # 创建单个订单数据
        order_id = kwargs.get('order_id', random.randint(100000, 999999))  # 订单ID，默认随机

        user = kwargs.get('user', self.user_factory.create())  # 用户，默认新建
        products = kwargs.get('products', [self.product_factory.create() for _ in range(random.randint(1, 5))])  # 产品列表，默认1~5个

        total = sum(p.price for p in products)  # 计算总价
        status = kwargs.get('status', random.choice(["Pending", "Shipped", "Delivered", "Cancelled"]))  # 状态，默认随机

        return OrderData(
            order_id=order_id,  # 订单ID
            user_id=user.user_id,  # 用户ID
            products=[p.product_id for p in products],  # 产品ID列表
            total=total,  # 总价
            status=status  # 状态
        )

    def create_batch(self, count: int, **kwargs) -> List[OrderData]:  # 批量创建订单数据
        return [self.create(**kwargs) for _ in range(count)]  # 返回订单数据列表

# ======================
# 工厂选择器
# ======================

class TestDataFactorySelector:  # 工厂选择器，根据类型返回对应工厂
    """根据类型选择对应的工厂"""
    def __init__(self):
        self.factories = {  # 工厂字典
            "user": UserDataFactory(),  # 用户工厂
            "product": ProductDataFactory(),  # 产品工厂
            "order": None  # 订单工厂，后面注入依赖
        }

        # 初始化 Order 工厂，传入依赖的 user 和 product 工厂
        self.factories["order"] = OrderDataFactory(
            self.factories["user"],
            self.factories["product"]
        )

    def get_factory(self, data_type: str) -> TestDataFactory:  # 获取指定类型的工厂
        factory = self.factories.get(data_type.lower())  # 小写查找
        if not factory:  # 没找到抛异常
            raise ValueError(f"Unsupported data type: {data_type}")
        return factory  # 返回工厂

# ======================
# 🧪 使用示例（可选，可直接运行查看效果）
# ======================

if __name__ == "__main__":  # 仅当直接运行本文件时执行
    factory_selector = TestDataFactorySelector()  # 创建工厂选择器

    # 创建单个用户
    user_factory = factory_selector.get_factory("user")  # 获取用户工厂
    user = user_factory.create()  # 创建用户
    print("单个用户数据:", user.to_dict())  # 打印用户数据

    # 创建多个产品
    product_factory = factory_selector.get_factory("product")  # 获取产品工厂
    products = product_factory.create_batch(3)  # 批量创建3个产品
    print("\n批量产品数据:")
    for p in products:
        print(p.to_dict())  # 打印每个产品数据

    # 创建一个订单（含用户、产品信息）
    order_factory = factory_selector.get_factory("order")  # 获取订单工厂
    order = order_factory.create()  # 创建订单
    print("\n订单数据:", order.to_dict())  # 打印订单数据

    # 创建一个自定义用户
    specific_user = user_factory.create(
        username="test_user_123",  # 指定用户名
        email="custom@example.com",  # 指定邮箱
        is_active=True  # 指定激活状态
    )
    print("\n特定用户数据:", specific_user.to_dict())  # 打印特定用户数据


