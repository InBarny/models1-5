# This is an auto-generated Django model module.
# You'll have to do the following manually to clean this up:
#   * Rearrange models' order
#   * Make sure each model has one field with primary_key=True
#   * Make sure each ForeignKey and OneToOneField has `on_delete` set to the desired behavior
#   * Remove `managed = False` lines if you wish to allow Django to create, modify, and delete the table
# Feel free to rename the models, but don't rename db_table values or field names.
from django.db import models


class Category(models.Model):
    id = models.IntegerField(primary_key=True)
    name = models.TextField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'category'
    def __str__(self):
        return self.name

class Variant(models.Model):
    id = models.IntegerField(primary_key=True)
    name = models.TextField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'variant'

class Role(models.Model):
    id = models.IntegerField(primary_key=True)
    name = models.TextField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'role'
    def __str__(self):
        return self.name

class Manufacturer(models.Model):
    id = models.IntegerField(primary_key=True)
    name = models.TextField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'manufacturer'

    def __str__(self):
        return self.name


class User(models.Model):
    id = models.IntegerField(primary_key=True)
    last_name = models.TextField(blank=True, null=True)
    first_name = models.TextField(blank=True, null=True)
    middle_name = models.TextField(blank=True, null=True)
    login = models.TextField(blank=True, null=True)
    role = models.ForeignKey(Role, models.DO_NOTHING, db_column='role_id', blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'user'

    def __str__(self):
        return f"{self.last_name} {self.first_name}"

class Subcategory(models.Model):
    id = models.IntegerField(primary_key=True)
    category= models.ForeignKey(Category, models.DO_NOTHING, db_column='category_id', blank=True, null=True)
    name = models.TextField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'subcategory'

    def __str__(self):
        return self.name



class Product(models.Model):
    id = models.IntegerField(primary_key=True)
    article = models.TextField(blank=True, null=True)
    subcategory= models.ForeignKey(Subcategory, models.DO_NOTHING, db_column='subcategory_id', blank=True, null=True)
    manufacturer= models.ForeignKey(Manufacturer, models.DO_NOTHING, db_column='manufacturer_id', blank=True, null=True)
    image = models.TextField(blank=True, null=True)
    name = models.TextField(blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    material = models.TextField(blank=True, null=True)
    price = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'product'
    def __str__(self):
        return self.name
class StockItem(models.Model):
    id = models.IntegerField(primary_key=True)
    product= models.ForeignKey(Product, models.DO_NOTHING, db_column='product_id', related_name='stock_items', blank=True, null=True)
    variant= models.ForeignKey(Variant, models.DO_NOTHING, db_column='variant_id', blank=True, null=True)
    available = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'stock_item'

class Order(models.Model):
    id = models.IntegerField(primary_key=True)
    order_number = models.IntegerField(blank=True, null=True)
    order_date = models.TextField(blank=True, null=True)  # This field type is a guess.
    user = models.ForeignKey(User, models.DO_NOTHING, db_column='user_id', blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'order'

class OrderItem(models.Model):
    id = models.IntegerField(primary_key=True)
    order = models.ForeignKey(Order, models.DO_NOTHING, db_column='order_id', blank=True, null=True)
    stock_item= models.ForeignKey(StockItem, models.DO_NOTHING, db_column='stock_item_id', blank=True, null=True)
    quantity = models.IntegerField(blank=True, null=True)
    price_per_unit = models.FloatField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'order_item'










