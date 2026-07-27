def success_response(data=None, message='success'):
    return {
        'code': 200,
        'message': message,
        'data': data,
    }

def error_response(message, code=400, data=None):
    return {
        'code': code,
        'message': message,
        'data': data,
    }

def paginated_response(results, count, page, page_size, total_pages):
    return {
        'code': 200,
        'message': 'success',
        'data': {
            'results': results,
            'count': count,
            'page': page,
            'page_size': page_size,
            'total_pages': total_pages,
        }
    }
