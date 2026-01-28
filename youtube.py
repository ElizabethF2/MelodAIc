import string, re, json, urllib2, pytube
import config

FORMAT = 'mp4'

class VideoTooLong(Exception): pass

def download(id, dir):
  yt = pytube.YouTube('https://www.youtube.com/watch?v='+id)
  length = int(yt.get_video_data()['args']['length_seconds'])
  limit = config.CONFIG['youtube']['length_limit']
  if length > limit: raise VideoTooLong()
  fname = id + ' ' + filter(lambda c: c in string.printable, yt.filename)
  yt.set_filename(fname)
  yt.get(FORMAT, yt.filter(FORMAT)[-1].resolution).download(dir)
  return fname + '.' + FORMAT

def get_ids_from_playlist(id):
  url = 'https://www.youtube.com/playlist?list='+id
  ids = []
  htm = urllib2.urlopen(url).read()
  while True:
    ids += re.findall(r'<a.+?pl-video-title-link.+?href="/watch\?v=([^\&]+)\&', htm)
    load_more = re.search(r'data-uix-load-more-href="([^"]+)"', htm)
    try:
      url = 'https://www.youtube.com' + load_more.group(1)
      j = json.loads(urllib2.urlopen(url).read())
      htm = '\n'.join(j.values())
    except AttributeError:
      break
  return ids

def get_related_ids(id):
  url = 'https://www.youtube.com/watch?v='+id
  html = urllib2.urlopen(url).read()
  return re.findall('href="/watch\?v=([^"]+)".+?content-link', html)
