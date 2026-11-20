from django.db import models
#from datetime import datetime

# Create your models here.


class Post(models.Model):
    title = models.CharField(max_length=100)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True, blank=True)
    creator = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.title} from {self.creator}"