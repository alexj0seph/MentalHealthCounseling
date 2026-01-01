import random

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render
from django.views import View

from .forms import (
    AppointmentFinishForm,
    AppointmentForm,
    LoginForm,
    RegisterForm,
    SettingsForm,
    TaskAddForm,
)
from .models import QUOTES, Appointment, Log, Task, User, Notify


def index(request):
    context = {}
    if request.user.is_authenticated:
        rand = random.randint(0, QUOTES.__len__() - 1)
        quote = QUOTES[rand]
        context["quote"] = quote
    return render(request, "index.html", context)


class Register(View):
    def get(self, request):
        form = RegisterForm()
        t = request.GET.get("type")
        context = {
            "form": form,
            "student": True if t == "s" else False,
        }
        return render(request, "register.html", context)

    def post(self, request):
        form = RegisterForm(request.POST)

        if form.is_valid():
            email = form.cleaned_data.get("email")
            phone = form.cleaned_data.get("phone")
            username = form.cleaned_data.get("username")
            password = form.cleaned_data.get("password")
            first_name = form.cleaned_data.get("first_name")
            last_name = form.cleaned_data.get("last_name")
            t = request.POST.get("type")

            if User.objects.filter(email=email).exists():
                messages.error(request, "A user with this email already exists")
                return redirect("/register")
            elif User.objects.filter(username=username).exists():
                messages.error(request, "A user with this username already exists")
                return redirect("/register")
            else:
                u = User.objects.create_user(
                    email=email,
                    phone=phone,
                    username=username,
                    first_name=first_name,
                    last_name=last_name,
                    password=password,
                    type=t,
                )

                if t == "counselor":
                    u.approved = False
                    u.save()

                messages.success(request, "User created")
                return redirect("/login")
        else:
            t = request.GET.get("type")
            context = {
                "form": form,
                "student": True if t == "s" else False,
            }
            return render(request, "register.html", context)


class Login(View):
    def get(self, request):
        form = LoginForm()
        return render(request, "login.html", {"form": form, "user": request.user})

    def post(self, request):
        form = LoginForm(request.POST)

        if form.is_valid():
            email = form.cleaned_data.get("email")
            password = form.cleaned_data.get("password")

            if not User.objects.filter(email=email).exists():
                messages.error(request, "User does not exist")
                return redirect("/login")

            user = get_object_or_404(User, email=email)

            user = authenticate(username=user.username, password=password)
            if user:
                login(request, user)
                Log.objects.create(user=user, date=user.last_login)

                user.online = True
                user.save()

                return redirect("/")
            else:
                messages.error(request, "Username or password is incorrect")
                return redirect("/login")
        else:
            messages.error(request, "Invalid form")
            return redirect("/login")


@login_required(login_url="/")
def _logout(request):
    request.user.online = False
    request.user.save()
    logout(request)
    return redirect("/")


@login_required(login_url="/login")
def deleteUser(request):
    id = request.POST.get("id")
    if id:
        u = get_object_or_404(User, pk=id)
        u.delete()
        return redirect("/counselors")
    else:
        u = request.user.username
        request.user.delete()
        messages.success(request, f"User {u} has been deleted")
        return redirect("/")


class Settings(LoginRequiredMixin, View):
    login_url = "/login"

    def get(self, request):
        user = request.user
        form = SettingsForm(
            initial={
                "username": user.username,
                "first_name": user.first_name,
                "last_name": user.last_name,
            }
        )

        return render(request, "settings.html", {"form": form})

    def post(self, request):
        form = SettingsForm(request.POST, request.FILES)

        if form.is_valid():
            user = request.user
            username = form.cleaned_data.get("username")
            first_name = form.cleaned_data.get("first_name")
            last_name = form.cleaned_data.get("last_name")
            pic = form.cleaned_data.get("pic")

            if pic != user.pic:
                user.pic = pic
                user.save()
            if username != user.username:
                user.username = username
                user.save()
            if first_name != user.first_name:
                user.first_name = first_name
                user.save()
            if last_name != user.last_name:
                user.last_name = last_name
                user.save()
        else:
            messages.error(request, "invalid form")

        return redirect("/settings")


@login_required(login_url="/login")
def user(request, username=None):
    context = {}
    context["profile"] = (
        request.user if not username else get_object_or_404(User, username=username)
    )

    def get_login_logs(profile):
        logs = (
            Log.objects.filter(user=profile)
            .values("date__date")
            .annotate(login_count=Count("id"))
            .order_by("date__date")
        )
        return (
            [log["date__date"].strftime("%Y-%m-%d") for log in logs],
            [log["login_count"] for log in logs],
        )

    if request.user.type == "counselor":
        appointments = Appointment.objects.filter(counselor=request.user)
        students = User.objects.filter(appointment_student__in=appointments).distinct()

        if context["profile"] == request.user or context["profile"] in students:
            context["taskable"] = context["profile"] != request.user

            context["taskable"] = context["profile"] != request.user
            context["dates"], context["login_counts"] = get_login_logs(
                context["profile"]
            )
    else:
        context["dates"], context["login_counts"] = get_login_logs(context["profile"])

    return render(request, "user.html", context)


@login_required(login_url="/login")
def students(request):
    students = User.objects.filter(type="student")
    return render(request, "students.html", {"students": students})


@login_required(login_url="/login")
def counselors(request):
    counselors = User.objects.filter(type="counselor")
    template = (
        "admin_counselors.html" if request.user.is_superuser else "counselors.html"
    )
    return render(request, template, {"counselors": counselors})


@login_required(login_url="/login")
def counselApprove(request):
    if request.method == "POST":
        cid = request.POST.get("cid")
        user = get_object_or_404(User, pk=cid)
        user.approved = not user.approved
        user.save()

        return redirect("/counselors")


class Book(LoginRequiredMixin, View):
    login_url = "/login"

    def get(self, request):
        form = AppointmentForm()
        cid = request.GET.get("cid")
        counselor = get_object_or_404(User, pk=cid)
        return render(request, "book.html", {"form": form, "counselor": counselor})

    def post(self, request):
        form = AppointmentForm(request.POST)
        cid = request.POST.get("cid")

        if cid:
            if form.is_valid():
                counselor = get_object_or_404(User, pk=cid)
                date = form.cleaned_data.get("date")
                title = form.cleaned_data.get("title")
                reason = form.cleaned_data.get("reason")

                Appointment.objects.create(
                    student=request.user,
                    counselor=counselor,
                    title=title,
                    reason=reason,
                    date=date,
                )
                messages.success(request, "Appointment created")
            else:
                messages.error(request, form.errors)

        return redirect("/bookings")


@login_required(login_url="/login")
def bookDelete(request):
    if request.method == "POST":
        bid = request.POST.get("bid")
        booking = get_object_or_404(Appointment, pk=bid)

        if request.user == booking.student:
            booking.delete()

        return redirect("/bookings")


@login_required(login_url="/login")
def bookApprove(request):
    if request.method == "POST":
        bid = request.POST.get("bid")
        booking = get_object_or_404(Appointment, pk=bid)

        booking.status = "approved"
        booking.save()

        return redirect("/bookings")


@login_required(login_url="/login")
def bookReject(request):
    if request.method == "POST":
        bid = request.POST.get("bid")
        booking = get_object_or_404(Appointment, pk=bid)

        if booking.status == "pending":
            booking.status = "rejected"
            booking.save()
        elif booking.status == "rejected":
            booking.status = "pending"
            booking.save()

        return redirect("/bookings")


@login_required(login_url="/login")
def bookLink(request):
    if request.method == "POST":
        bid = request.POST.get("bid")
        link = request.POST.get("link")
        booking = get_object_or_404(Appointment, pk=bid)

        booking.link = link
        booking.status = "linked"
        booking.save()

        return redirect("/bookings")


class Finish(LoginRequiredMixin, View):
    login_url = "/login"

    def get(self, request):
        bid = request.GET.get("bid")
        form = AppointmentFinishForm()
        booking = get_object_or_404(Appointment, pk=bid)

        return render(request, "finish.html", {"form": form, "booking": booking})

    def post(self, request):
        bid = request.POST.get("bid")
        form = AppointmentFinishForm(request.POST, request.FILES)
        booking = get_object_or_404(Appointment, pk=bid)

        if form.is_valid():
            result = form.cleaned_data.get("result")
            file = form.cleaned_data.get("file")
            booking.result = result
            booking.status = "finished"
            booking.file = file
            booking.save()
        else:
            messages.error(request, form.errors)

        return redirect("/bookings")


@login_required(login_url="/login")
def updateResource(request):
    if not request.user.is_superuser:
        return redirect("/bookings")

    if request.method == "POST":
        bid = request.POST.get("bid")
        file = request.FILES.get("file")
        booking = get_object_or_404(Appointment, pk=bid)
        booking.file = file
        booking.save()

        return redirect("/bookings")


@login_required(login_url="/login")
def bookings(request):
    t = request.user.type
    if t == "student":
        bookings = Appointment.objects.filter(student=request.user)
    elif t == "counselor":
        bookings = Appointment.objects.filter(counselor=request.user)
    else:
        bookings = Appointment.objects.all()
    return render(request, "bookings.html", {"bookings": bookings})


class TaskAdd(LoginRequiredMixin, View):
    def get(self, request):
        form = TaskAddForm()
        sid = request.GET.get("sid")
        student = get_object_or_404(User, pk=sid)
        return render(request, "task.html", {"form": form, "student": student})

    def post(self, request):
        form = TaskAddForm(request.POST)

        if form.is_valid():
            sid = request.POST.get("sid")
            title = form.cleaned_data.get("title")
            text = form.cleaned_data.get("text")
            student = get_object_or_404(User, pk=sid)

            appointments = Appointment.objects.filter(counselor=request.user)
            students = User.objects.filter(
                appointment_student__in=appointments
            ).distinct()

            if student not in students:
                messages.error(
                    request,
                    "Cannot create a task for that student. Make an appointment first.",
                )

            Task.objects.create(
                student=student, counselor=request.user, title=title, text=text
            )
            messages.success(request, "Task created")
        else:
            messages.error(request, "Invalid form")

        return redirect("/tasks")


@login_required(login_url="/login")
def taskFinish(request):
    if request.method == "POST":
        tid = request.POST.get("tid")
        task = get_object_or_404(Task, pk=tid)

        if request.user == task.student:
            task.status = "finished"
            task.save()

        return redirect("/tasks")


@login_required(login_url="/login")
def tasks(request):
    t = request.user.type
    if t == "student":
        tasks = Task.objects.filter(student=request.user)
    elif t == "counselor":
        tasks = Task.objects.filter(counselor=request.user)
    else:
        tasks = Task.objects.all()
    return render(request, "tasks.html", {"tasks": tasks})


@login_required(login_url="/login")
def moods(request):
    if request.user.type == "counselor":
        appointments = Appointment.objects.filter(counselor=request.user)
        students = User.objects.filter(appointment_student__in=appointments).distinct()
    else:
        students = User.objects.filter(type="student")

    student_data = {}
    for student in students:
        logs = (
            Log.objects.filter(user=student)
            .values("date__date")
            .annotate(login_count=Count("id"))
            .order_by("date__date")
        )

        dates = [log["date__date"].strftime("%Y-%m-%d") for log in logs]
        login_counts = [log["login_count"] for log in logs]

        student_data[student.username] = {
            "name": student.first_name + " " + student.last_name,
            "dates": dates,
            "login_counts": login_counts,
        }

    return render(request, "moods.html", {"student_data": student_data})


@login_required(login_url="/login")
def notifyClear(request):
    nid = request.POST.get("nid")
    notify = get_object_or_404(Notify, pk=nid)
    if notify.counselor == request.user:
        notify.cleared = True
        notify.save()
    return redirect("/notifications")


@login_required(login_url="/login")
def notifications(request):
    notifications = Notify.objects.filter(counselor=request.user, cleared=False)
    notifications.all().update(seen=True)
    return render(request, "notifications.html", {"notifications": notifications})
# ====================chat bot ===============================

from django.shortcuts import render
from django.http import JsonResponse
from .ml_model import chatbot_reply

def chat_page(request):
    return render(request, "chatbot/chat.html")

def chat_api(request):
    if request.method == "POST":
        message = request.POST.get("message", "")
        reply = chatbot_reply(message)
        return JsonResponse({"reply": reply})