# app/utils/debug_utils.py
import requests

def check_server_status():
    """Check Django server status and return details"""
    urls_to_check = [
        "http://127.0.0.1:8000/api/",
        "http://127.0.0.1:8000/api/login/",
        "http://localhost:8000/api/",
        "https://127.0.0.1:8000/api/",  # This should fail on dev server
    ]
    
    results = {}
    
    for url in urls_to_check:
        try:
            response = requests.get(url, timeout=3)
            results[url] = {
                'status': 'success',
                'status_code': response.status_code,
                'content_type': response.headers.get('content-type', 'unknown')
            }
        except requests.exceptions.SSLError as e:
            results[url] = {
                'status': 'ssl_error',
                'error': str(e)
            }
        except requests.exceptions.ConnectionError as e:
            results[url] = {
                'status': 'connection_error',
                'error': str(e)
            }
        except Exception as e:
            results[url] = {
                'status': 'error',
                'error': str(e)
            }
    
    return results

def print_server_status():
    """Print server status for debugging"""
    results = check_server_status()
    print("\n" + "="*50)
    print("SERVER STATUS CHECK")
    print("="*50)
    
    for url, result in results.items():
        print(f"\nURL: {url}")
        if result['status'] == 'success':
            print(f"  ✅ Status: {result['status_code']}")
            print(f"  Content-Type: {result['content_type']}")
        else:
            print(f"  ❌ Status: {result['status']}")
            print(f"  Error: {result.get('error', 'Unknown error')}")
    
    print("\n" + "="*50)