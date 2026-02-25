import datetime as dt

def get_actual_time():
    h = dt.datetime.strftime(dt.datetime.now(),"%H:%M")

    prefix = str(int(h[0:2])-3)
            
    if len(prefix) > 1:
        hour = str(prefix) + ":" + str(h[3:])
    else:
        hour = str("0" + prefix) + ":" + str(h[3:])

    return hour

def get_actual_date():
    h = dt.datetime.strftime(dt.datetime.now(),"%d/%m/%Y")

    return h

