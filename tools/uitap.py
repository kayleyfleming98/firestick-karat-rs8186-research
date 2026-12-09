import re, sys, subprocess, time

ADB = r'adb'
DEV = '<DEVICE_IP>:5555:5555'

def sh(cmd):
    return subprocess.run([ADB, '-s', DEV, 'shell', cmd], capture_output=True, text=True).stdout

def dump(path=r'C:\analysis\ui-tap.xml'):
    sh('uiautomator dump /sdcard/ui-tap.xml')
    subprocess.run([ADB, '-s', DEV, 'pull', '/sdcard/ui-tap.xml', path], capture_output=True)
    return open(path, encoding='utf8', errors='replace').read()

def find_bounds(xml, text):
    # find node containing text=... then its bounds
    for m in re.finditer(r'<node[^>]*text="([^"]*)"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', xml):
        if text.lower() in m.group(1).lower():
            return tuple(int(m.group(i)) for i in range(2, 6))
    # try content-desc
    for m in re.finditer(r'<node[^>]*content-desc="([^"]*)"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', xml):
        if text.lower() in m.group(1).lower():
            return tuple(int(m.group(i)) for i in range(2, 6))
    return None

def tap_text(xml, text):
    b = find_bounds(xml, text)
    if not b:
        print('NOT FOUND:', text)
        return False
    x = (b[0] + b[2]) // 2
    y = (b[1] + b[3]) // 2
    print(f'tap "{text}" at {x},{y} (bounds {b})')
    sh(f'input tap {x} {y}')
    time.sleep(1.2)
    return True

if __name__ == '__main__':
    target = sys.argv[1] if len(sys.argv) > 1 else None
    xml = dump()
    if target:
        tap_text(xml, target)
