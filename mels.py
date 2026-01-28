import os, math, librosa, struct, gzip
import config

ALLOWED_ID_CHARS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_ .!@%'

def compute(path):
  mels = []
  y, sr = librosa.load(path)
  S = librosa.feature.melspectrogram(y=y, sr=sr, n_mels=config.CONFIG['mels']['mel_bins'])
  slices = config.CONFIG['mels']['slices']
  for f in S:
    for i in xrange(slices):
      mels.append(f[int(math.ceil(i * len(f) / slices))])
  return mels

def length():
  return config.CONFIG['mels']['mel_bins'] * config.CONFIG['mels']['slices']

class Mel_Cache(object):
  ids, id2mels, size = None, None, None

  def __init__(self, size=100):
    self.size = size
    self.reload()

  def set_file(self, id, path):
    mels = compute(path)
    self[id] = mels
    return mels

  def cache_path(self, key):
    if len(set(key) - set(ALLOWED_ID_CHARS)) > 0:
      raise KeyError('Invalid chars in key: ' + key)
    path = os.path.join(config.CONFIG['paths']['mel_cache'], key)
    return path

  def __getitem__(self, key):
    try:
      self.ids.insert(0, self.ids.pop(self.ids.index(key)))
      return self.id2mels[key]
    except (ValueError, KeyError):
      try:
        with gzip.open(self.cache_path(key), 'rb') as f:
          mels = list(struct.unpack('%sd' % length(), f.read()))
      except IOError:
        raise KeyError
      except struct.error:
        raise ValueError
      self.ids.insert(0, key)
      self.id2mels[key] = mels
      if len(self.id2mels) > self.size:
        del self.id2mels[self.ids.pop()]
      return mels

  def __setitem__(self, key, value):
    try: self.ids.insert(0, self.ids.pop(self.ids.index(key)))
    except ValueError: self.ids.insert(0, key)
    with gzip.open(self.cache_path(key), 'wb') as f:
      f.write(struct.pack('%sd' % length(), *value))
    self.id2mels[key] = value
    if len(self.id2mels) > self.size:
      del self.id2mels[self.ids.pop()]

  def keys(self):
    return os.listdir(config.CONFIG['paths']['mel_cache'])

  def __iter__(self):
    return self.keys().__iter__()

  def __len__(self):
    return len(self.keys())

  def clear(self):
    self.reload()
    for file in os.listdir(config.CONFIG['paths']['mel_cache']):
      os.remove(os.path.join(config.CONFIG['paths']['mel_cache'], file))

  def reload(self):
    self.ids = []
    self.id2mels = {}
    try: os.makedirs(config.CONFIG['paths']['mel_cache'])
    except: pass
