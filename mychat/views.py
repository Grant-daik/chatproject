from django.shortcuts import render

# Create your views here.

def index(request):
    return render(request, 'mychat/index.html')

#def room(request, room_name):
    #return render(request, 'mychat/room.html', {'room_name': room_name})
