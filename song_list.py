import config

class Song_List(object):
  like, dislike = None, None

  def __init__(self):
    self.reload()

  def reload(self):
    self.like = []
    self.dislike = []
    try:
      with open(config.CONFIG['paths']['songs'], 'r') as f:
        for line in f:
          line = line.rstrip().split(',')
          if line[0] == 'like':
            self.like.append(line[1])
          if line[0] == 'dislike':
            self.dislike.append(line[1])
    except IOError:
      with open(config.CONFIG['paths']['songs'], 'a'):
        pass

  def append(self, songs, like):
    self.reload()
    if len(songs) > 0:
      with open(config.CONFIG['paths']['songs'], 'a') as f:
        for id in songs:
          if id not in self.like and id not in self.dislike:
            f.write(('like,' if like else 'dislike,')+id+'\n')
            (self.like if like else self.dislike).append(id)
