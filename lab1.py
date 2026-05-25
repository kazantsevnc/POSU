import json

with open('input.json', 'r', encoding='utf-8') as file:
    data = json.load(file)
print(data)

for index in range(len(data)):
    i=data[index]
    if type(i) is list:
        q = 0
        d=len(i)
        for a in range(d):
            if a % 2 == 0:
                print(i[a-q], a)
                del i[a - q]
                q += 1
        print(i)
    elif type(i) is dict:
        new_dict = {}
        for key, value in i.items():
            new_dict[key.upper()] = value
        i.clear()
        i.update(new_dict)
        print(i)
    elif type(i) is str:
        data[index] = i[:len(i)//2]
print(json.dumps(data, ensure_ascii=False, indent=2))
