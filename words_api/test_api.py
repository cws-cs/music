#!/usr/bin/env python3
import requests
import json
import time

BASE_URL = 'http://localhost:8090/api/v1'

def print_response(title, response):
    print(f"\n{'='*60}")
    print(f"{title}")
    print(f"{'='*60}")
    print(f"Status Code: {response.status_code}")
    try:
        data = response.json()
        print(f"Response: {json.dumps(data, ensure_ascii=False, indent=2)}")
    except:
        print(f"Response: {response.text}")
    print(f"{'='*60}\n")

def test_register():
    print("\n" + "="*60)
    print("测试用户注册接口")
    print("="*60)
    
    payload = {
        "username": "test_user",
        "email": "test@example.com",
        "password": "test123456",
        "confirm_password": "test123456"
    }
    
    response = requests.post(f"{BASE_URL}/users/register/", json=payload)
    print_response("注册成功", response)
    
    return response

def test_login():
    print("\n" + "="*60)
    print("测试用户登录接口")
    print("="*60)
    
    payload = {
        "email": "test@example.com",
        "password": "test123456"
    }
    
    response = requests.post(f"{BASE_URL}/users/login/", json=payload)
    print_response("登录成功", response)
    
    if response.status_code == 200:
        data = response.json()
        return data['data']['token']
    return None

def test_profile(token):
    print("\n" + "="*60)
    print("测试获取用户信息接口")
    print("="*60)
    
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(f"{BASE_URL}/users/profile/", headers=headers)
    print_response("获取用户信息", response)

def test_recommend():
    print("\n" + "="*60)
    print("测试首页推荐接口")
    print("="*60)
    
    response = requests.get(f"{BASE_URL}/music/recommend/")
    print_response("获取推荐", response)

def test_ranking():
    print("\n" + "="*60)
    print("测试热门榜单接口")
    print("="*60)
    
    response = requests.get(f"{BASE_URL}/music/ranking/")
    print_response("获取榜单", response)

def test_categories():
    print("\n" + "="*60)
    print("测试曲风分类接口")
    print("="*60)
    
    response = requests.get(f"{BASE_URL}/music/categories/")
    print_response("获取分类", response)

def test_search():
    print("\n" + "="*60)
    print("测试搜索接口")
    print("="*60)
    
    response = requests.get(f"{BASE_URL}/music/search/?keyword=音乐&type=song")
    print_response("搜索歌曲", response)

def test_song_detail():
    print("\n" + "="*60)
    print("测试歌曲详情接口")
    print("="*60)
    
    response = requests.get(f"{BASE_URL}/music/songs/1/")
    print_response("获取歌曲详情", response)

def test_play_record(token):
    print("\n" + "="*60)
    print("测试播放记录接口")
    print("="*60)
    
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"song_id": 1}
    
    response = requests.post(f"{BASE_URL}/music/play/", json=payload, headers=headers)
    print_response("记录播放", response)

def test_official_playlists():
    print("\n" + "="*60)
    print("测试官方歌单接口")
    print("="*60)
    
    response = requests.get(f"{BASE_URL}/playlists/official/")
    print_response("获取官方歌单列表", response)

def test_official_playlist_detail():
    print("\n" + "="*60)
    print("测试官方歌单详情接口")
    print("="*60)
    
    response = requests.get(f"{BASE_URL}/playlists/official/1/")
    print_response("获取官方歌单详情", response)

def test_user_playlists(token):
    print("\n" + "="*60)
    print("测试用户歌单接口")
    print("="*60)
    
    headers = {"Authorization": f"Bearer {token}"}
    
    response = requests.get(f"{BASE_URL}/playlists/user/", headers=headers)
    print_response("获取用户歌单列表", response)
    
    payload = {"name": "我的新歌单", "description": "测试歌单"}
    response = requests.post(f"{BASE_URL}/playlists/user/", json=payload, headers=headers)
    print_response("创建用户歌单", response)
    
    return response

def test_user_playlist_detail(token, playlist_id):
    print("\n" + "="*60)
    print("测试用户歌单详情接口")
    print("="*60)
    
    headers = {"Authorization": f"Bearer {token}"}
    
    response = requests.get(f"{BASE_URL}/playlists/user/{playlist_id}/", headers=headers)
    print_response("获取用户歌单详情", response)
    
    payload = {"name": "修改后的歌单名"}
    response = requests.put(f"{BASE_URL}/playlists/user/{playlist_id}/", json=payload, headers=headers)
    print_response("更新用户歌单", response)

def test_user_playlist_songs(token, playlist_id):
    print("\n" + "="*60)
    print("测试歌单歌曲操作接口")
    print("="*60)
    
    headers = {"Authorization": f"Bearer {token}"}
    
    payload = {"song_id": 1}
    response = requests.post(f"{BASE_URL}/playlists/user/{playlist_id}/songs/", json=payload, headers=headers)
    print_response("添加歌曲到歌单", response)

def test_favorites(token):
    print("\n" + "="*60)
    print("测试收藏接口")
    print("="*60)
    
    headers = {"Authorization": f"Bearer {token}"}
    
    response = requests.get(f"{BASE_URL}/favorites/songs/", headers=headers)
    print_response("获取收藏列表", response)
    
    payload = {"song_id": 1}
    response = requests.post(f"{BASE_URL}/favorites/songs/", json=payload, headers=headers)
    print_response("收藏歌曲", response)

def test_history(token):
    print("\n" + "="*60)
    print("测试播放历史接口")
    print("="*60)
    
    headers = {"Authorization": f"Bearer {token}"}
    
    response = requests.get(f"{BASE_URL}/history/", headers=headers)
    print_response("获取播放历史", response)

def test_logout(token):
    print("\n" + "="*60)
    print("测试退出登录接口")
    print("="*60)
    
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.post(f"{BASE_URL}/users/logout/", headers=headers)
    print_response("退出登录", response)

def main():
    print("\n" + "*"*60)
    print("音乐时光 API 接口测试脚本")
    print("*"*60)
    print(f"测试地址: {BASE_URL}")
    print("*"*60)
    
    try:
        test_register()
        
        token = test_login()
        if not token:
            print("\n登录失败，无法继续测试需要登录的接口")
            return
        
        test_profile(token)
        test_recommend()
        test_ranking()
        test_categories()
        test_search()
        test_song_detail()
        test_play_record(token)
        test_official_playlists()
        test_official_playlist_detail()
        
        playlist_response = test_user_playlists(token)
        playlist_id = None
        if playlist_response.status_code == 200:
            data = playlist_response.json()
            playlist_id = data['data']['id']
        
        if playlist_id:
            test_user_playlist_detail(token, playlist_id)
            test_user_playlist_songs(token, playlist_id)
        
        test_favorites(token)
        test_history(token)
        test_logout(token)
        
        print("\n" + "*"*60)
        print("所有接口测试完成!")
        print("*"*60)
        
    except requests.exceptions.ConnectionError:
        print("\n错误: 无法连接到服务器")
        print("请确保 Django 服务已启动在 http://localhost:8000")
    except Exception as e:
        print(f"\n测试过程中发生错误: {e}")

if __name__ == "__main__":
    main()
