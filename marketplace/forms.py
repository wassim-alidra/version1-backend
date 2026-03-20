from django import forms
from .models import Category, Product, Farmer, FarmerProduct, Buyer, CartItem, Transporter, User, MinistryAdmin, Notification, Complaint

class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name', 'description']

class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['name', 'category', 'description']

class FarmerProfileForm(forms.ModelForm):
    class Meta:
        model = Farmer
        fields = ['user', 'experience_years']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['user'].queryset = User.objects.filter(role='farmer').exclude(farmer_profile__isnull=False)

class FarmerProductForm(forms.ModelForm):
    class Meta:
        model = FarmerProduct
        fields = ['farmer', 'product', 'quantity', 'price_per_kg']

class BuyerProfileForm(forms.ModelForm):
    class Meta:
        model = Buyer
        fields = ['user']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['user'].queryset = User.objects.filter(role='buyer').exclude(buyer_profile__isnull=False)

class AddToCartForm(forms.ModelForm):
    buyer_id = forms.ModelChoiceField(queryset=Buyer.objects.all(), label="Select Buyer to add to their Cart")
    
    class Meta:
        model = CartItem
        fields = ['farmer_product', 'quantity']
        # cart and unit_price logic handled in view

class TransporterProfileForm(forms.ModelForm):
    class Meta:
        model = Transporter
        fields = ['user', 'vehicle_type', 'vehicle_number', 'availability']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['user'].queryset = User.objects.filter(role='transporter').exclude(transporter_profile__isnull=False)

class MinistryAdminProfileForm(forms.ModelForm):
    class Meta:
        model = MinistryAdmin
        fields = ['user']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['user'].queryset = User.objects.filter(role='admin').exclude(ministry_admin_profile__isnull=False)

class TestUserCreationForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput)

    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'full_name', 'phone', 'address', 'status', 'role']

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password'])
        if commit:
            user.save()
        return user

class NotificationForm(forms.ModelForm):
    TARGET_CHOICES = (
        ('all_users', 'All Users'),
        ('all_farmers', 'All Farmers'),
        ('specific_user', 'Specific User'),
    )
    target_type = forms.ChoiceField(choices=TARGET_CHOICES)
    
    class Meta:
        model = Notification
        fields = ['target_type', 'user', 'title', 'message']
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['user'].required = False
        self.fields['user'].label = "Specific User (if applicable)"

class ComplaintForm(forms.ModelForm):
    class Meta:
        model = Complaint
        fields = ['subject', 'message']
