from django.db import models
from django.contrib.auth.models import User

# Create your models here.
class Contact(models.Model):
    name=models.CharField(max_length=200)
    phone=models.CharField(max_length=20)
    email=models.EmailField()
    message=models.TextField()
    
class Category(models.Model):
    title=models.CharField(max_length=200) #veg.items
    image=models.ImageField(upload_to="category_images",null=True)
    
    def __str__(self):
        return self.title

class Momo(models.Model):
    name=models.CharField(max_length=200) #veg steam momo
    category=models.ForeignKey(Category, on_delete=models.CASCADE,related_name="items") #veg
    desc=models.TextField()
    image=models.ImageField(upload_to="Momo_images")
    price=models.DecimalField(max_digits=8,decimal_places=2)
    is_available=models.BooleanField(default=True)
    
    def __str__(self):
        return self.name
    
class EmailVerification(models.Model):
    user=models.ForeignKey(User, on_delete=models.CASCADE)
    token=models.CharField(max_length=6)
    created_at=models.DateTimeField(auto_now=True)