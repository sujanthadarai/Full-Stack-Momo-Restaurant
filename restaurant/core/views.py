from django.shortcuts import render,redirect
from .models import *
from django.contrib import messages
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.contrib.auth import authenticate,login,logout,get_user_model
import re 
import qrcode #pip install qrcode
from django.contrib.auth.decorators import login_required
import random
from django.core.mail import send_mail
from django.utils import timezone
from datetime import timedelta
from django.contrib.auth.forms import PasswordChangeForm
User=get_user_model()
import logging
logger=logging.getLogger('django')
# Create your views here.
def index(request):
    category=Category.objects.all()
    
    cateid=request.GET.get('category')
    momo=None
    
    try:
        
        if cateid=='all':
            momo=Momo.objects.filter(is_available=True)
        elif cateid:
            momo=Momo.objects.filter(category=cateid,is_available=True)
        else:
            momo=Momo.objects.filter(is_available=True)
        if request.method == 'POST':
            name=request.POST['name']
            phone=request.POST['phone']
            email=request.POST.get('email')
            message=request.POST['message']
            
            
            Contact.objects.create(name=name,phone=phone,message=message,email=email)
            return redirect('index')
        
    except Exception as e:
        logger.error(e,exc_info=True)
    
    context={
        'category':category,
        'momo':momo
    }
    # response=render(request,'core/index.html',context)
    # response.set_cookie("fav_color","blue",max_age=3600)
    # request.cookie.get("fav_color")
    
    return render(request,'core/index.html',context)

@login_required(login_url='log_in')
def about(request):
    return render(request,'core/about.html')

@login_required(login_url='log_in')
def menu(request):
    category=Category.objects.all()
    qr=qrcode.make(f"http://127.0.0.1:8000/{request.path}")
    qr.save("core/static/images/qr.png")
    
    context={
        'category':category
    }
    return render(request,'core/menu.html',context)
def service(request):
    return render(request,'core/services.html')
def testemonial(request):
    return render(request,'core/testemonial.html')
def contact(request):
    return render(request,'core/contact.html')

'''

Authentication(who are you): verify identity of user
 
Authriazation :(what can you do ): provide permission after login 
'''
'''
================================================================
================================================================
                                   Auth Part
================================================================
================================================================

'''
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
def register(request):
    if request.method == 'POST':
        fname=request.POST['fname']
        lname=request.POST['lname']
        username=request.POST['username'] #sujan710
        email=request.POST['email']
        password=request.POST['password']
        password1=request.POST['password1']
        if password == password1:
            
            if User.objects.filter(username=username).exists():
                messages.error(request,"username is already exists")
                return redirect('register')
            if User.objects.filter(email=email).exists():
                messages.error(request,"email is already exists")
                return redirect('register')
            
            if not re.search(r'[A-Z]',password) :
                messages.error(request,"password must contain at least one upper case")
                return redirect('register')
            if not re.search(r'\d',password):
                messages.error(request,"password must contain at least one digit case")
                return redirect('register')
 
            try:
                user=User(username=username,email=email,first_name=fname)
                
                validate_password(password,user=user) #abc
                user=User.objects.create_user(first_name=fname,last_name=lname,username=username,email=email,password=password,is_active=False)
                token=str(random.randint(100000,999999))
                request.session['email']=email
                EmailVerification.objects.create(user=user,token=token)
                subject="Email Verfication"
                message=f"Dear {username} your email verfication code is {token}"
                from_email='sujanthadarai710@gmail.com'
                recipient_list=[email]
                send_mail(subject=subject,message=message,from_email=from_email,recipient_list=recipient_list,fail_silently=False)

                messages.success(request,"your account is successfully register verfiy email !!!")
                return redirect('email_verify') 
            except ValidationError as e:
                for error in e.messages:
                    messages.error(request,error)
                return redirect('register')  
                
            
        else:
            messages.error(request,'password and confirm password doesnot match !!!')
            return redirect('register')
    return render(request,'accounts/register.html')

def log_in(request):
    
    if request.user.is_authenticated:
        return redirect('index')
    if request.method == 'POST':
        username=request.POST.get("username")
        password=request.POST.get('password')
        remember_me=request.POST.get('remember_me') #on or None
        
        if not User.objects.filter(username=username).exists():
            messages.error(request,'username is not register yet!!!')
            return redirect('log_in')
        u=User.objects.get(username=username)
        if not u.is_active:
            messages.error(request,'first verify you email to login ')
            return redirect('email_verify')
        
        user=authenticate(username=username,password=password) #sujan710 or None
        
        if user is not None:
            login(request,user)
            if remember_me:
                request.session.set_expiry(3600)
            else:
                request.session.set_expiry(0)
            messages.success(request,f"welcome Back! {request.user.username}")
            
            next=request.POST.get('next','') #/menu/
           
            
            return redirect(next if next else 'index')
        else:
            messages.error(request,"password Invalid")
            return redirect("log_in")
        
    
    next=request.GET.get('next','')
    return render(request,'accounts/login.html',{'next':next})

def log_out(request):
    logout(request)
    return redirect('log_in')

def email_verify(request):
    if request.method == 'POST':
        email=request.session['email']
        token=request.POST['token']
        
        try:
            user=User.objects.get(email=email)
            email_verify=EmailVerification.objects.get(user=user,token=token)
            if timezone.now() > email_verify.created_at + timedelta(minutes=5):
                messages.error(request,'token expired!!!')
                email_verify.delete()
                return redirect('email_verify')
            user.is_active=True
            user.save()
            email_verify.delete()
            del request.session['email']
            return redirect('log_in')
        except User.DoesNotExist:
            messages.error(request,"email doesnot exists")
            return redirect('email_verify')
        except EmailVerification.DoesNotExist:
            messages.error(request,"invalid Token")
            return redirect("email_verify")
            
    return render(request,'accounts/email_verify.html')

@login_required(login_url='log_in')
def password_change(request):
    form=PasswordChangeForm(user=request.user)
    if request.method == 'POST':
        form=PasswordChangeForm(user=request.user,data=request.POST)
        if form.is_valid():
            form.save()
            return redirect('log_in')
    return render(request,'accounts/password_change.html',{'form':form})


'''
Domain Name :human readable address to access your website on server

https://www.sujanthadarai.com

https =protocol : it tell your browser how to cummincate with server
www -->sub domain (option)
# mail.example.com #email system
# ftp.example.com

sujanthadarai.com -->root domain 
.com -->top level domain -->.org,.np.com,

hosting :renting space on a computer(server)

type of hosting 
shared hosting : a server
vps hosting :physical server divided into virtual server
dedicated hosting : 
cloud hosting :AWS ,azure 

pip freeze > requirements.txt
pip install -r requirements.txt



Git & Github

Git : version control system 
it allows developer :
-it track code 
-it help to work on team
-it record all history of project()

django project 
day 1: login created
day 2 : login & register page
day 3 : Login & register ,landing page

project : save ,resave ,change ,delete 

Github : website that help to developer to store or track project on oneline using git
github allows :
project backup
team collaborator


'''