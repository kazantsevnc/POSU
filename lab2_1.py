import os
import sys
import json
import stat

def scan(path, is_root=False):
    try:
        st = os.lstat(path)
    except OSError:
        return None

    if stat.S_ISDIR(st.st_mode):
        typ = "dir"
    elif stat.S_ISREG(st.st_mode):
        typ = "normal"
    elif stat.S_ISCHR(st.st_mode):
        typ = "char"
    elif stat.S_ISBLK(st.st_mode):
        typ = "block"
    else:
        return None

    name = "" if is_root else os.path.basename(path)
    node = {"type": typ, "name": name}

    if typ == "dir":
        try:
            entries = os.listdir(path)
        except PermissionError:
            entries = []  
        children = []
        for entry in entries:
            child = scan(os.path.join(path, entry), is_root=False)
            if child:
                children.append(child)
        if children:
            node["children"] = children

    elif typ == "normal":
        node["size"] = st.st_size

    return node


if len(sys.argv) != 2:
    print("Комманда: python3 task2_1.py <путь_к_поддереву>")
    sys.exit(1)

root_path = sys.argv[1]

if not os.path.exists(root_path):
    print(f"Ошибка: путь '{root_path}' не существует")
    sys.exit(1)

root = scan(root_path, is_root=True)
if root is None:
    print("Ошибка: корневой узел имеет неподдерживаемый тип или недоступен")
    sys.exit(1)

output = {"children": [root]}
print(json.dumps(output, ensure_ascii=False, indent=4))
