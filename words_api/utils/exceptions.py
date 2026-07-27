from rest_framework.views import exception_handler
from rest_framework.exceptions import AuthenticationFailed, PermissionDenied, NotFound, ValidationError


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)

    if response is not None:
        if isinstance(exc, AuthenticationFailed):
            data = {
                'code': 401,
                'message': '认证失败，请重新登录',
                'data': None
            }
        elif isinstance(exc, PermissionDenied):
            data = {
                'code': 403,
                'message': '没有权限访问该资源',
                'data': None
            }
        elif isinstance(exc, NotFound):
            data = {
                'code': 404,
                'message': '资源不存在',
                'data': None
            }
        elif isinstance(exc, ValidationError):
            error_messages = []
            for field, errors in exc.detail.items():
                if isinstance(errors, list):
                    error_messages.extend(errors)
                else:
                    error_messages.append(str(errors))
            data = {
                'code': 400,
                'message': error_messages[0] if error_messages else '参数验证失败',
                'data': None
            }
        else:
            data = {
                'code': response.status_code,
                'message': str(exc.detail) if hasattr(exc, 'detail') else '服务器错误',
                'data': None
            }

        response.data = data
        response.status_code = 200

    return response