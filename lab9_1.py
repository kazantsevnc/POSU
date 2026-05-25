import redis

r=redis.Redis(decode_responses=True)

clist=r.lrange('clist',0,-1)
chash=r.hgetall('chash')

slist = [i for i in clist if i in chash]

shash={}
for key, value in chash.items():
    if key in clist:
        shash[key]=str(2*int(value))
    else:
        shash[key]='0'

r.delete('slist','shash')
r.rpush('slist',*slist)
r.hset('shash', mapping=shash)
