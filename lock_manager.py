import redis
import time
import uuid

class RedisLock:
    def __init__(self, redis_client, key, expire_ms=5000):
        self.redis = redis_client
        self.key = f"lock:{key}"
        self.expire_ms = expire_ms
        self.token = str(uuid.uuid4()) 

    def acquire(self):
        return self.redis.set(
            self.key, 
            self.token, 
            nx=True, 
            px=self.expire_ms
        )

    def release(self):
        lua_script = """
        if redis.call("get", KEYS[1]) == ARGV[1] then
            return redis.call("del", KEYS[1])
        else
            return 0
        end
        """
        self.redis.eval(lua_script, 1, self.key, self.token)