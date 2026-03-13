import subprocess
import sys

def open_safari_vnexpress():
    url = "https://vnexpress.net"
    try:
        # Mở Safari và truy cập vnexpress.net trên macOS
        subprocess.run(["open", "-a", "Safari", url], check=True)
        print(f"Đã mở Safari và truy cập {url}")
    except FileNotFoundError:
        print("Lệnh 'open' không tìm thấy. Đây có thể không phải macOS.")
        sys.exit(1)
    except subprocess.CalledProcessError as e:
        print(f"Lỗi khi mở Safari: {e}")
        sys.exit(1)

if __name__ == "__main__":
    open_safari_vnexpress()
