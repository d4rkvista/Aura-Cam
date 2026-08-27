import ctypes

def get_screen_resolution():
    """Windows-specific screen size detection via user32."""
    try:
        user32 = ctypes.windll.user32
        user32.SetProcessDPIAware()
        width = user32.GetSystemMetrics(0)
        height = user32.GetSystemMetrics(1)
        return width, height
    except Exception:
        # Fallback if not on Windows or ctypes call fails
        return 1920, 1080