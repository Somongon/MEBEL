"""
Модели данных для приложения MEBEL
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, ForeignKey, Text, Enum
from sqlalchemy.orm import relationship
import enum

from backend.database import Base


class DesignCategory(str, enum.Enum):
    """Категории дизайнов"""
    KITCHEN = "kitchen"
    CABINET = "cabinet"
    MATERIAL = "material"


class OrderStatus(str, enum.Enum):
    """Статусы заказов"""
    PENDING = "pending"  # Ожидание звонка менеджера
    CONSULTATION = "consultation"  # На консультации
    DESIGN_SELECTION = "design_selection"  # Выбор дизайна
    IN_PRODUCTION = "in_production"  # В производстве
    READY = "ready"  # Готово к отправке
    DELIVERED = "delivered"  # Доставлено
    COMPLETED = "completed"  # Завершено
    CANCELLED = "cancelled"  # Отменено


class User(Base):
    """Пользователь (клиент)"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    phone = Column(String(20), nullable=True)
    full_name = Column(String(255), nullable=True)
    password_hash = Column(String(255), nullable=False)
    
    # Социальные сети
    telegram_id = Column(String(50), unique=True, nullable=True)
    telegram_username = Column(String(100), nullable=True)
    
    # Статус
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Связи
    orders = relationship("Order", back_populates="user")
    consultations = relationship("Consultation", back_populates="user")
    
    def __repr__(self):
        return f"<User {self.email}>"


class Design(Base):
    """Дизайн кухни, шкафа или материала"""
    __tablename__ = "designs"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    category = Column(Enum(DesignCategory), default=DesignCategory.KITCHEN, nullable=False)
    
    # Цена за базовую комплектацию
    base_price = Column(Float, nullable=False)
    
    # Фото и ссылки
    image_url = Column(String(500), nullable=True)
    thumbnail_url = Column(String(500), nullable=True)
    
    # Характеристики
    width = Column(Integer, nullable=True)  # ширина в см
    height = Column(Integer, nullable=True)  # высота в см
    depth = Column(Integer, nullable=True)  # глубина в см
    
    # Материал
    material = Column(String(100), nullable=True)
    color = Column(String(100), nullable=True)
    style = Column(String(100), nullable=True)  # классика, минимализм, лофт, хай-тек...
    
    # Популярность
    popularity_score = Column(Float, default=0.0)
    views_count = Column(Integer, default=0)
    
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Связи
    orders = relationship("Order", back_populates="design")
    options = relationship("DesignOption", back_populates="design")
    
    def __repr__(self):
        return f"<Design {self.name} - {self.category}>"


class DesignOption(Base):
    """Опции дизайна (цвета, материалы, размеры и т.д.)"""
    __tablename__ = "design_options"
    
    id = Column(Integer, primary_key=True, index=True)
    design_id = Column(Integer, ForeignKey("designs.id"), nullable=False)
    
    name = Column(String(255), nullable=False)  # "Белый", "Серый", "Большой размер"
    description = Column(Text, nullable=True)
    
    # Дополнительная цена за эту опцию
    price_modifier = Column(Float, default=0.0)
    
    # Фото опции
    image_url = Column(String(500), nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Связи
    design = relationship("Design", back_populates="options")
    order_options = relationship("OrderOption", back_populates="option")
    
    def __repr__(self):
        return f"<DesignOption {self.name}>"


class Order(Base):
    """Заказ клиента"""
    __tablename__ = "orders"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    design_id = Column(Integer, ForeignKey("designs.id"), nullable=False)
    
    # Данные из фото кухни (если загружалось)
    kitchen_photo_url = Column(String(500), nullable=True)
    
    # Размеры кухни (в см)
    kitchen_width = Column(Integer, nullable=True)
    kitchen_height = Column(Integer, nullable=True)
    kitchen_depth = Column(Integer, nullable=True)
    
    # Расчёты
    base_price = Column(Float, nullable=False)  # Базовая цена дизайна
    options_price = Column(Float, default=0.0)  # Сумма цены опций
    total_price = Column(Float, nullable=False)  # Итоговая цена
    
    # Валюта
    currency = Column(String(3), default="RUB")
    
    # Статус
    status = Column(Enum(OrderStatus), default=OrderStatus.PENDING)
    
    # Комментарии
    client_notes = Column(Text, nullable=True)  # Пожелания клиента
    manager_notes = Column(Text, nullable=True)  # Примечания менеджера
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Связи
    user = relationship("User", back_populates="orders")
    design = relationship("Design", back_populates="orders")
    options = relationship("OrderOption", back_populates="order")
    
    def __repr__(self):
        return f"<Order #{self.id} - {self.status}>"


class OrderOption(Base):
    """Выбранные опции в заказе"""
    __tablename__ = "order_options"
    
    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False)
    option_id = Column(Integer, ForeignKey("design_options.id"), nullable=False)
    
    # Цена опции на момент заказа
    price = Column(Float, nullable=False)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Связи
    order = relationship("Order", back_populates="options")
    option = relationship("DesignOption", back_populates="order_options")


class Consultation(Base):
    """История консультаций с клиентом"""
    __tablename__ = "consultations"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Канал общения
    channel = Column(String(50), nullable=False)  # "website", "telegram", "email"
    
    # Сообщение клиента
    client_message = Column(Text, nullable=False)
    
    # Ответ AI
    ai_response = Column(Text, nullable=True)
    
    # Статус
    resolved = Column(Boolean, default=False)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Связи
    user = relationship("User", back_populates="consultations")
    
    def __repr__(self):
        return f"<Consultation #{self.id} - {self.channel}>"


class Material(Base):
    """Материалы для мебели"""
    __tablename__ = "materials"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    category = Column(String(100), nullable=True)  # "wood", "plastic", "metal", "glass"
    
    # Цена за единицу (м², шт и т.д.)
    price_per_unit = Column(Float, nullable=False)
    unit = Column(String(20), default="м²")  # единица измерения
    
    # Характеристики
    color = Column(String(100), nullable=True)
    durability = Column(String(100), nullable=True)  # "low", "medium", "high"
    
    image_url = Column(String(500), nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<Material {self.name}>"
