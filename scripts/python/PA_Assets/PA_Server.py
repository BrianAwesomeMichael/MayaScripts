import json
import sys

if (sys.version_info >(3,0)):
    from urllib import request, parse
else:
    #import urllib2 #import request, parse
    from urllib2 import Request, urlopen, URLError, HTTPError

#URL = 'http://192.168.1.201/Meditech/AddMayaInfoToDatabase.php'

def GrabData ( URL, id ) :
    if (sys.version_info >(3,0)):
        req = request.Request(URL + "?id=" + str(id) ) #3.0
        
        with request.urlopen(req) as response:
            try:
                html_response = response.read()
                encoding = response.headers.get_content_charset('utf-8')
                decoded_html = html_response.decode(encoding)
                print (decoded_html)
                return decoded_html
            except Exception as ex:
                print (ex)
                return "error: "+ str(ex)
        pass
    else:
        req = Request(URL + "?id=" + str(id) )

        try:
            response = urlopen(req)
        except HTTPError as e:
            print ('The server couldn\'t fulfill the request.')
            print ('Error code: ', e.code)
        except URLError as e:
            print ('We failed to reach a server.')
            print ('Reason: ', e.reason)
        else:
            # everything is fine
            #print ( response.read() )
            jsonstr = response.read().decode("utf-8")
            jsonstr = jsonstr[:len(jsonstr)] #removes bullshit in v2 of python?
            return json.loads(jsonstr)

def DeleteData ( URL, id ) :
    if (sys.version_info >(3,0)):
        req = request.Request(URL + "?id=" + str(id) + "&delete=true" ) #3.0
        
        with request.urlopen(req) as response:
            try:
                html_response = response.read()
                encoding = response.headers.get_content_charset('utf-8')
                decoded_html = html_response.decode(encoding)
                print (decoded_html)
                return decoded_html
            except Exception as ex:
                print (ex)
                return "error: "+ str(ex)
    else:
        req = Request(URL + "?id=" + str(id) + "&delete=true" )

        try:
            response = urlopen(req)
        except HTTPError as e:
            print ('The server couldn\'t fulfill the request.')
            print ('Error code: ', e.code)
        except URLError as e:
            print ('We failed to reach a server.')
            print ('Reason: ', e.reason)
        else:
            # everything is fine
            #print ( response.read() )
            return response.read()

def SendData ( URL, data ) :
    if (sys.version_info >(3,0)):
        print (data)
        jsonData = json.dumps(data) #python 3.0
        jsonDataBytes = jsonData.encode('utf-8')
        req = request.Request(URL)
        req.add_header('Content-Type', 'application/json; charset=utf-8')
        req.add_header('Content-Length', len(jsonDataBytes))

        with request.urlopen(req,jsonDataBytes) as response:
            try:
                html_response = response.read()
                encoding = response.headers.get_content_charset('utf-8')
                decoded_html = html_response.decode(encoding)
                print (decoded_html)
                return decoded_html
            except Exception as ex:
                print (ex)
                return "error: "+ str(ex)

    else:
        #python 2.7
        data = json.dumps(data)
        clen = len(data)
        req = Request(URL, data, {'Content-Type': 'application/json', 'Content-Length': clen})
        try:
            f = urlopen(req)
            response = f.read()
            f.close()
            return response
        except Exception as ex:
            print (ex)
            return "error: " + str(ex)
