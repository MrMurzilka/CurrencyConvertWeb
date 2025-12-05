from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
#from django.contrib.auth.models import UserManager
from django.db import models

# Create your models here.

class UserManager(BaseUserManager):
    def create_user(self, email, nickname, password=None):
        if not email:
            raise ValueError('Пользователь должен иметь email')
        user = self.model(
            email=self.normalize_email(email),
            nickname=nickname,
        )
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, nickname, password):
        user = self.create_user(
            email,
            password=password,
            nickname=nickname,
        )
        user.role = User.Role.ADMIN
        user.is_admin = True
        user.save(using=self._db)
        return user

class User(AbstractBaseUser):

    class Role(models.TextChoices):
        GUEST = 'GUEST', 'Гость'
        STAFF = 'STAFF', 'Сотрудник'
        ADMIN = 'ADMIN', 'Администратор'

    nickname = models.CharField(max_length=255, blank=True)
    email = models.EmailField(
        verbose_name='email address',
        max_length=255,
        unique=True,
    )
    is_active = models.BooleanField(default=True)
    is_admin = models.BooleanField(default=False)
    role = models.CharField(
        max_length=50,
        choices=Role.choices,
        default=Role.GUEST
    )

    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['nickname']

    def __str__(self):
        return self.email

    def has_perm(self, perm, obj=None):
        return True

    def has_module_perms(self, app_label):
        return True

    @property
    def is_staff(self):
        return self.is_admin



class UserLastCurrency(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    currencyfrom = models.CharField(max_length=255)
    currencyto = models.CharField(max_length=255)
    amount = models.IntegerField()

    class Meta:
        db_table = 'currency'
        verbose_name = 'Последний запрос'
        verbose_name_plural = 'Последние запросы'

    def __str__(self):
        return f'{self.user.email} - {self.amount} {self.currencyfrom} to {self.currencyto}'