from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import PlayHistory
from .serializers import PlayHistorySerializer
from utils.response import success_response, error_response

class HistoryListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        page = int(request.query_params.get('page', 1))
        page_size = int(request.query_params.get('page_size', 20))
        history = PlayHistory.objects.filter(user=request.user, is_deleted=False).order_by('-play_time')
        count = history.count()
        history = history[(page-1)*page_size:page*page_size]
        return Response({
            'code': 200,
            'message': 'success',
            'data': {
                'results': PlayHistorySerializer(history, many=True).data,
                'count': count,
                'page': page,
                'page_size': page_size,
            }
        })

class HistoryDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, history_id):
        try:
            history = PlayHistory.objects.get(id=history_id, user=request.user, is_deleted=False)
            history.is_deleted = True
            history.save()
            return Response(success_response(message='删除成功'))
        except PlayHistory.DoesNotExist:
            return Response(error_response('记录不存在', 404))

class HistoryClearView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request):
        PlayHistory.objects.filter(user=request.user, is_deleted=False).update(is_deleted=True)
        return Response(success_response(message='清空成功'))
