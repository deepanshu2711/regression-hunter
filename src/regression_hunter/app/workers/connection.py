from redis import Redis
from rq import Queue

redis_conn = Redis(host="localhost",port=6379,db=0)
error_queue = Queue("error-processing",connection=redis_conn)
