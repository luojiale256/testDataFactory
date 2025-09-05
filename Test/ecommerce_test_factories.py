# =========================
# 导入必要的库
# =========================

from abc import ABC, abstractmethod  # 用于定义抽象基类
from datetime import datetime, timedelta  # 用于处理日期时间
import random  # 用于生成随机数据
from typing import List, Dict  # 类型注解，提高代码可读性
import string  # 用于生成随机字符串（本例未直接用到，但常用于用户名等生成）

#工厂模式电商项目

# =========================
# 1. 基础数据模型（抽象类）
# =========================

class TestData(ABC):
    """
    测试数据的抽象基类（父类）。
    所有具体的测试数据模型（如用户、商品、订单）都要继承这个类，
    并实现 to_dict() 方法，用于将对象转换为字典格式，方便打印或传输。
    """
    @abstractmethod
    def to_dict(self) -> Dict:
        """将当前对象的数据转换为一个字典，便于输出或序列化"""
        pass


# =========================
# 2. 用户相关模型和工厂
# =========================

class User(TestData):
    """
    用户数据模型，表示系统中的一个用户（买家/消费者）。
    包括用户ID、用户名、邮箱、是否激活、创建时间等字段。
    """
    def __init__(self, user_id: int, username: str, email: str, is_active: bool, created_at: datetime):
        self.user_id = user_id          # 用户唯一标识
        self.username = username        # 用户名
        self.email = email              # 用户邮箱
        self.is_active = is_active      # 是否激活账户
        self.created_at = created_at    # 账户创建时间

    def to_dict(self) -> Dict:
        """将用户对象转换为字典格式"""
        return {
            "user_id": self.user_id,
            "username": self.username,
            "email": self.email,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat()  # 将 datetime 转为字符串
        }


class UserFactory:
    """
    用户数据工厂，用于生成 User 类的测试数据。
    支持生成单个用户（create）和批量生成用户（create_batch）。
    """
    def create(self, **kwargs) -> User:
        # 如果调用方没有传参，则使用随机生成的默认值
        user_id = kwargs.get('user_id', random.randint(1000, 9999))  # 用户ID，默认随机
        username = kwargs.get('username', self._random_username())  # 用户名，默认随机生成
        email = kwargs.get('email', f"{username}@example.com")      # 邮箱，基于用户名生成
        is_active = kwargs.get('is_active', random.choice([True, False]))  # 是否激活，随机
        created_at = kwargs.get('created_at', datetime.now() - timedelta(days=random.randint(0, 365)))  # 创建时间，随机在过去一年内
        return User(user_id, username, email, is_active, created_at)

    def create_batch(self, count: int, **kwargs) -> List[User]:
        """批量生成多个用户，数量由 count 指定"""
        return [self.create(**kwargs) for _ in range(count)]

    def _random_username(self) -> str:
        """生成一个随机的用户名，如 user_1234"""
        prefixes = ['user', 'buyer', 'shopper', 'customer']  # 用户名前缀选项
        suffix = ''.join(random.choices(string.digits, k=4))  # 4位数字后缀
        return f"{random.choice(prefixes)}_{suffix}"  # 拼接前缀+后缀


# =========================
# 3. 商品相关模型和工厂
# =========================

class Product(TestData):
    """
    商品数据模型，表示电商平台中的一个商品。
    包括商品ID、名称、价格、分类、是否库存充足等字段。
    """
    def __init__(self, product_id: int, name: str, price: float, category: str, in_stock: bool):
        self.product_id = product_id    # 商品唯一标识
        self.name = name                # 商品名称
        self.price = price              # 商品价格
        self.category = category        # 商品分类，如电子产品、服装等
        self.in_stock = in_stock        # 是否有库存

    def to_dict(self) -> Dict:
        """将商品对象转换为字典格式"""
        return {
            "product_id": self.product_id,
            "name": self.name,
            "price": self.price,
            "category": self.category,
            "in_stock": self.in_stock
        }


class ProductFactory:
    """
    商品数据工厂，用于生成 Product 类的测试数据。
    支持生成单个商品和批量生成。
    """
    def create(self, **kwargs) -> Product:
        product_id = kwargs.get('product_id', random.randint(10000, 99999))
        name = kwargs.get('name', self._random_product_name())
        price = kwargs.get('price', round(random.uniform(10.0, 500.0), 2))  # 随机价格，保留两位小数
        category = kwargs.get('category', random.choice(['Electronics', 'Clothing', 'Books', 'Home & Kitchen']))
        in_stock = kwargs.get('in_stock', random.choice([True, False]))
        return Product(product_id, name, price, category, in_stock)

    def create_batch(self, count: int, **kwargs) -> List[Product]:
        return [self.create(**kwargs) for _ in range(count)]

    def _random_product_name(self) -> str:
        """生成一个随机的商品名称，如 Super Phone"""
        adjectives = ['Super', 'Eco', 'Smart', 'Deluxe', 'Wireless']
        nouns = ['Phone', 'Headphones', 'Laptop', 'Bag', 'Monitor', 'Shirt']
        return f"{random.choice(adjectives)} {random.choice(nouns)}"


# =========================
# 4. 订单相关模型和工厂
# =========================

class Order(TestData):
    """
    订单数据模型，表示用户下的一个订单。
    包括订单ID、用户ID、商品ID列表、订单总金额、订单状态等。
    """
    def __init__(self, order_id: int, user_id: int, product_ids: List[int], total_amount: float, status: str):
        self.order_id = order_id          # 订单唯一标识
        self.user_id = user_id            # 下单用户ID
        self.product_ids = product_ids    # 订单中包含的商品ID列表
        self.total_amount = total_amount  # 订单总金额
        self.status = status              # 订单状态，如 Pending（待处理）、Shipped（已发货）等

    def to_dict(self) -> Dict:
        return {
            "order_id": self.order_id,
            "user_id": self.user_id,
            "product_ids": self.product_ids,
            "total_amount": self.total_amount,
            "status": self.status
        }


class OrderFactory:
    """
    订单数据工厂，用于生成 Order 类的测试数据。
    该工厂依赖 UserFactory 和 ProductFactory，因为订单关联用户和商品。
    """
    def __init__(self, user_factory, product_factory):
        self.user_factory = user_factory      # 用户工厂，用于生成下单用户
        self.product_factory = product_factory  # 商品工厂，用于生成订单中的商品

    def create(self, **kwargs) -> Order:
        order_id = kwargs.get('order_id', random.randint(100000, 999999))
        user = kwargs.get('user', self.user_factory.create())  # 如果没传用户，就生成一个默认用户
        num_products = kwargs.get('num_products', random.randint(1, 4))  # 订单中商品数量，1~4个
        products = self.product_factory.create_batch(num_products)  # 批量生成商品

        product_ids = [p.product_id for p in products]  # 提取商品ID列表
        total_amount = sum(p.price for p in products)  # 计算订单总金额

        status = kwargs.get('status', random.choice(['Pending', 'Shipped', 'Delivered', 'Cancelled']))
        return Order(order_id, user.user_id, product_ids, total_amount, status)

    def create_batch(self, count: int, **kwargs) -> List[Order]:
        return [self.create(**kwargs) for _ in range(count)]


# =========================
# 5. 工厂选择器（统一获取工厂）
# =========================

class EcommerceFactorySelector:
    """
    电商工厂选择器，用于统一管理并获取用户、商品、订单的工厂实例。
    目的是简化工厂的获取，避免手动一个个创建。
    """
    def __init__(self):
        self.user_factory = UserFactory()          # 用户工厂
        self.product_factory = ProductFactory()    # 商品工厂
        self.order_factory = OrderFactory(self.user_factory, self.product_factory)  # 订单工厂，注入依赖

    def get_user_factory(self):
        return self.user_factory

    def get_product_factory(self):
        return self.product_factory

    def get_order_factory(self):
        return self.order_factory


# =========================
# 6. 🧪 使用示例（运行此文件即可看到效果）
# =========================

if __name__ == "__main__":
    # 创建一个工厂选择器，用于获取各种工厂
    selector = EcommerceFactorySelector()

    # 获取具体的工厂
    user_factory = selector.get_user_factory()
    product_factory = selector.get_product_factory()
    order_factory = selector.get_order_factory()

    # 示例 1：创建一个用户
    user = user_factory.create()
    print("🛒 用户数据:", user.to_dict())

    # 示例 2：创建多个（3个）商品
    products = product_factory.create_batch(3)
    print("\n📦 商品数据:")
    for p in products:
        print(p.to_dict())

    # 示例 3：创建一个订单（包含用户、多个商品、总金额、状态）
    order = order_factory.create()
    print("\n📋 订单数据:", order.to_dict())