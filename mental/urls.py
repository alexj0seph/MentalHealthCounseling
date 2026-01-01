from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path

from app import views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", views.index, name="home"),
    path("register/", views.Register.as_view(), name="register"),
    path("login/", views.Login.as_view(), name="login"),
    path("logout/", views._logout, name="logout"),
    path("delete-user/", views.deleteUser, name="delete-user"),
    path("settings/", views.Settings.as_view(), name="settings"),
    path("user/", views.user, name="user"),
    path("user/<str:username>", views.user, name="user"),
    path("students/", views.students, name="students"),
    path("counselors/", views.counselors, name="counselors"),
    path("counsel-approve/", views.counselApprove, name="counsel-approve"),
    path("book/", views.Book.as_view(), name="book"),
    path("book-delete/", views.bookDelete, name="book-delete"),
    path("book-approve/", views.bookApprove, name="book-approve"),
    path("book-reject/", views.bookReject, name="book-reject"),
    path("book-link/", views.bookLink, name="book-link"),
    path("book-finish/", views.Finish.as_view(), name="book-finish"),
    path("bookings/", views.bookings, name="bookings"),
    path("task-add/", views.TaskAdd.as_view(), name="task-add"),
    path("task-finish/", views.taskFinish, name="task-finish"),
    path("tasks/", views.tasks, name="tasks"),
    path("moods/", views.moods, name="moods"),
    path("notifications/", views.notifications, name="notifications"),
    path("notify-clear/", views.notifyClear, name="notify-clear"),
    path("update-resource", views.updateResource, name="update-resource"),
path("api/", views.chat_api, name="chat_api"),
path("chatpp/", views.chat_page, name="chat_page")

]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
