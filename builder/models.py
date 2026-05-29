from django.db import models
from django.utils.text import slugify

class GeneratedSite(models.Model):
    STATUS_CHOICES = [
        ('Draft', 'Rascunho'),
        ('Published', 'Publicado'),
    ]

    title = models.CharField(max_length=200, verbose_name="Título")
    slug = models.SlugField(max_length=200, unique=True, blank=True, verbose_name="Slug")
    prompt = models.TextField(verbose_name="Prompt Original")
    html_content = models.TextField(verbose_name="Conteúdo HTML")
    css_content = models.TextField(verbose_name="Conteúdo CSS")
    status = models.CharField(
        max_length=20, 
        choices=STATUS_CHOICES, 
        default='Published', 
        verbose_name="Status"
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Data de Criação")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Data de Atualização")

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Site Gerado"
        verbose_name_plural = "Sites Gerados"

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.title)
            slug = base_slug
            if not slug:
                slug = "site-sem-titulo"
            
            temp_slug = slug
            counter = 1
            while GeneratedSite.objects.filter(slug=temp_slug).exists():
                temp_slug = f"{slug}-{counter}"
                counter += 1
            self.slug = temp_slug
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title
