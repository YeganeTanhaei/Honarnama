from django.contrib import admin
from . import models

# Register your models here.
# admin.site.register(models.PaperMaterialPoster)
# admin.site.register(models.PaperMaterialTract)
# admin.site.register(models.Banner)
# admin.site.register(models.Flexi)
# admin.site.register(models.Poster)
# admin.site.register(models.Tract)
# admin.site.register(models.Label)
# admin.site.register(models.ProductCategory)
# admin.site.register(models.Stamp)
# admin.site.register(models.SignageManufacturing)
# admin.site.register(models.BusinessCard)
admin.site.register(models.Image)
# admin.site.register(models.Category)
# admin.site.register(models.Product)
admin.site.register(models.Order)

admin.site.register(models.Profile)


# class CategoryAdmin(admin.ModelAdmin):
#     list_display = ('name', 'parent')
#     search_fields = ('name',)


class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'category')
    list_filter = ('category', 'is_sale')
    search_fields = ('name',)


# admin.site.register(models.Category, CategoryAdmin)
admin.site.register(models.Product, ProductAdmin)


# mixing profile information and user information
class ProfileInline(admin.StackedInline):
    model = models.Profile


# extend user model
class UserAdmin(admin.ModelAdmin):
    model = models.User
    field = ['username', 'first_name', 'last_name', 'email']
    inlines = [ProfileInline]


# unregister django default user stuff
admin.site.unregister(models.User)
#  re register new user stuff
admin.site.register(models.User, UserAdmin)


@admin.register(models.Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'parent', 'image')
    list_filter = ('parent',)
    search_fields = ('name',)

    def get_form(self, request, obj=None, **kwargs):
        form = super().get_form(request, obj, **kwargs)

        # غیرفعال کردن دکمه + در کنار فیلد والد (parent)
        if 'parent' in form.base_fields:
            # با این دستور، دکمه سبز رنگ + از کنار فیلد والد حذف می‌شود
            form.base_fields['parent'].widget.can_add_related = False
            # دکمه ویرایش (مداد) و حذف را هم برمی‌داریم که شلوغ نشود
            form.base_fields['parent'].widget.can_change_related = False
            form.base_fields['parent'].widget.can_delete_related = False

        return form


class SubCategoryInline(admin.TabularInline):
    model = models.Category
    fk_name = 'parent'
    extra = 0
    fields = ('name', 'image')
    can_delete = True


@admin.register(models.Brand)
class BrandAdmin(admin.ModelAdmin):
    list_display = ('title',)

@admin.register(models.TeamMember)
class TeamMemberAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'designation')