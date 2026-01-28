if __name__ == '__main__': print 'Loading...'
import os, multiprocessing, Queue, random, tempfile, datetime, dateutil.relativedelta, json
import song_list, mels, brain, youtube, config

logo = """
             @.
             +@@
             @@@;
             @@@@
            +@@@@#
            @@@'@@
            @@@ @@@
           '@@. @@@            ,
           @@@  @@@        .  ..       ,          .            `;@
           @@@  #@@       . ..`.       .          .   '@    @@@,
          ,@@,  @@@      .. `. .       .  `.      .  @@@,     @
          @@@   @@@      .. `. ,  ..   .  ...     .  @@+@     @       .
          @@@  @@@@      .` `` .  ..  .. `. .    `. ,@@@@@@,  @     ...
   :; ,; ,@@+ @@@@       .     ` `..  .  .` .  ...` #@@'@#    @    ..
  .` . ' `@@  @@@       `.    ``  .   .  .``.  . .  @@  #@    +    ..
 ; ';.:` :@@   :        `.    `   ..  .   ..  . .   :@  `@   '@@#:  ....
 '; ,. `,; @             `            .       ..         @ +++
   ,'.`` `'`
  ;;;.;;; `
  '''.`', '                                 MelodAIc
   ,`.``. .
 ;   . :`'
  ;; . ,,
    . `
"""

songs = song_list.Song_List()
mel_cache = mels.Mel_Cache()

try: os.makedirs(config.CONFIG['paths']['new_songs'])
except: pass
try: os.makedirs(config.CONFIG['paths']['liked_songs'])
except: pass
try: os.makedirs(config.CONFIG['paths']['disliked_songs'])
except: pass

def main_menu():
  while True:
    print '\n\n\n'
    print logo
    print ''
    print ' 1) Import Songs from Playlist'
    print ' 2) Import Songs Manually'
    print ' 3) Train Network'
    print ' 4) Find New Songs'
    print ' 5) Record Preferences'
    print ' 6) Edit Configuration in Default Editor'
    print ' 7) Manage Cache'
    print ' Q) Quit'
    print ''

    c = raw_input(config.CONFIG['prompt'])
    print '\n'
    if c == '1':
      import_from_playlist()
    elif c == '2':
      import_songs_manually()
    elif c == '3':
      train_network()
    elif c == '4':
      find_new_songs()
    elif c == '5':
      record_preferences()
    elif c == '6':
      edit_config()
    elif c == '7':
      manage_cache()
    elif c == 'q' or c == 'Q':
      break
    else:
      print 'Invalid Selection!'

def import_from_playlist():
  print ' - Import from Playlists - '
  print ''
  print 'Please enter a playlist ID:'
  id = raw_input(config.CONFIG['prompt'])
  print 'Do you (l)ike or (d)islike the songs in this playlist?'
  liked = raw_input(config.CONFIG['prompt']).upper().startswith('L')
  print 'Getting videos...'
  videos = youtube.get_ids_from_playlist(id)
  print 'Saving...'
  songs.append(videos, liked)
  print 'Done!'

def import_songs_manually():
  print ' - Import Songs Manually - '
  print ''
  print 'Are you importing songs you (l)ike or (d)islike?'
  liked = raw_input(config.CONFIG['prompt']).upper().startswith('L')
  print 'Enter a list of YouTube video IDs separated by commas:'
  ids = raw_input(config.CONFIG['prompt'])
  ids = map(str.strip, ids.split(','))
  print 'Saving...'
  songs.append(ids, liked)
  print 'Done!'

def id2mel(a):
  id, tdir = a
  m = None
  try:
    tpath = None
    m = mel_cache[id]
    if len(m) != mels.length(): raise ValueError()
  except KeyError, ValueError:
    try:
      print 'Downloading ' + id + '...'
      fname = youtube.download(id, tdir)
      print 'Processing ' + fname + '...'
      tpath = os.path.join(tdir, fname)
      m = mel_cache.set_file(id, tpath)
    except Exception as ex:
      print 'skipping, reason: ' + str(ex)
      pass
  finally:
    try: os.remove(tpath)
    except: pass
  return m

def build_data_set():
  p = multiprocessing.Pool(config.CONFIG['training']['pool_size'])
  for liked, ids in [(True, songs.like), (False, songs.dislike)]:
    if config.CONFIG['training']['shuffle_songs']:
      ids = ids[:]
      random.shuffle(ids)
    if liked:
      liked_ids = ids[:config.CONFIG['training']['max_mels']]
    else:
      disliked_ids = ids[:config.CONFIG['training']['max_mels']]
  tdir = tempfile.mkdtemp()
  liked_mels = filter(None, p.map(id2mel, zip(liked_ids, [tdir]*len(liked_ids))))
  disliked_mels = filter(None, p.map(id2mel, zip(liked_ids, [tdir]*len(disliked_ids))))
  os.rmdir(tdir)
  p.terminate()
  return liked_mels, disliked_mels

def train_network():
  print ' - Train Network - '
  print ''
  print 'Building data set...'
  start = datetime.datetime.now()
  liked_mels, disliked_mels = build_data_set()
  print str(len(liked_mels)) + ' liked, ' + str(len(disliked_mels)) + ' disliked'
  d = dateutil.relativedelta.relativedelta(datetime.datetime.now(), start)
  print 'Building took %d hour(s) %d minute(s) %s second(s)' % (d.hours, d.minutes, d.seconds)
  print 'Training network...'
  start = datetime.datetime.now()
  try:
    brain.train(liked_mels, disliked_mels)
    if config.CONFIG['training']['verbose']:
      for cat, ids in [('liked', songs.like), ('disliked', songs.dislike)]:
        for id in ids:
          try: m = mel_cache[id]
          except KeyError: continue
          print cat + ' ' + id + ' ' + repr(brain.activate(m))
  except IndexError:
    print 'Error: Need a bigger dataset to train!'
  d = dateutil.relativedelta.relativedelta(datetime.datetime.now(), start)
  print 'Training took %d hour(s) %d minute(s) %s second(s)' % (d.hours, d.minutes, d.seconds)

def print_table(table, limit=None):
  print ''
  max_title, max_score = 25, 25
  for song in table:
    max_title = max(max_title, len(song[0])+3)
    max_score = max(max_score, len(json.dumps(song[1]))+3)
  print '   ID & Title'.ljust(max_title) + '|' + '  Score (Out of 100)'
  print ' ' + '-'*(max_title-1) + '+' + '-'*max_score
  for song in table[:limit]:
    print ('  ' + song[0]).ljust(max_title) + '| ' + json.dumps(song[1])
  if limit is not None and len(table) > limit: print '   ...'
  print ''

def id2mel_worker(in_q, out_q, tdir):
  while True:
    id = in_q.get()
    print 'Downloading ' + id + '...'
    try:
      tpath = None
      fname = youtube.download(id, tdir)
      tpath = os.path.join(tdir, fname)
      print 'Processing ' + fname + '...'
      m = mels.compute(tpath)
    except Exception as ex:
      print 'skipping, reason: ' + str(ex)
      try: os.remove(tpath)
      except: pass
      out_q.put(None)
      continue
    out_q.put((id, fname, tpath, m))

def find_new_songs():
  start = datetime.datetime.now()
  print ' - Find New Songs - '
  print ''
  print 'Loading brain...'

  try:
    brain.load()
  except:
    print 'Try adding more songs and training the network first.'
    return

  limit = config.CONFIG['discovery']['max_related_age']
  limit = limit if limit is None else -limit
  liked_vids = songs.like[limit:]
  random.shuffle(liked_vids)
  new_vids, vids_to_check, unrecorded_vids = [], [], []

  try:
    for path in [
                 config.CONFIG['paths']['new_songs'],
                 config.CONFIG['paths']['liked_songs'],
                 config.CONFIG['paths']['disliked_songs']
                ]:
      for file in os.listdir(path):
        if file.endswith('.' + youtube.FORMAT):
          unrecorded_vids.append(file.split()[0])
  except IOError:
    pass

  print 'Discovering new songs...'
  while len(new_vids) < config.CONFIG['discovery']['max_find']:
    try:
      vid = vids_to_check.pop()
      if vid not in (songs.like+songs.dislike+new_vids+unrecorded_vids): new_vids.append(vid)
    except IndexError:
      try: lvid = liked_vids.pop()
      except IndexError: break
      print 'Checking related songs for ' + lvid + '...'
      vids_to_check += youtube.get_related_ids(lvid)

  print 'Found ' + str(len(new_vids)) + ' new song(s).'

  song_table = []
  random.shuffle(new_vids)
  tdir = tempfile.mkdtemp()
  in_q, out_q = multiprocessing.Queue(), multiprocessing.Queue()
  p = multiprocessing.Pool(config.CONFIG['discovery']['pool_size'], id2mel_worker,(in_q, out_q, tdir))
  for id in new_vids:
    in_q.put(id)
  for idx in xrange(len(new_vids)):
    res = out_q.get()
    if res is not None:
      id, fname, tpath, m = res

      cats = brain.activate(m)
      score = (cats[1] - cats[0] + 1) * 50

      print (
             '\n ' + str(idx+1) + ' of ' + str(len(new_vids)) + '   ' +
             fname + '   Score: ' + json.dumps(score) + '\n'
            )

      song_table.append((fname,score,tpath,id,m))
      song_table.sort(reverse=True, key=lambda s:s[1])
      songs_to_remove = song_table[config.CONFIG['discovery']['max_save']:]
      song_table = song_table[:config.CONFIG['discovery']['max_save']]
      for song in songs_to_remove: os.remove(song[2])
    if (
        config.CONFIG['discovery']['print_table_interval'] is not None and
        idx%config.CONFIG['discovery']['print_table_interval']==config.CONFIG['discovery']['print_table_interval']-1
       ):
        print_table(song_table, limit=config.CONFIG['discovery']['print_table_limit'])

  for song in song_table:
    os.rename(song[2], os.path.join(config.CONFIG['paths']['new_songs'], song[0]))
    mel_cache[song[3]] = song[4]

  os.rmdir(tdir)
  p.terminate()

  print_table(song_table, limit=config.CONFIG['discovery']['print_table_limit'])
  print 'Saved ' + str(len(song_table)) + ' song(s).'
  d = dateutil.relativedelta.relativedelta(datetime.datetime.now(), start)
  print 'Finding songs took %d hour(s) %d minute(s) %s second(s)' % (d.hours, d.minutes, d.seconds)
  print '\nDone!'

def record_preferences():
  print ' - Record Preferences - '
  print ''
  if set(os.listdir(config.CONFIG['paths']['new_songs'])) != set(['like','dislike']):
    print 'Warning: Some songs still haven\'t been catogorized!'
  print 'Recording...'
  for liked, path in [
                      (True,config.CONFIG['paths']['liked_songs']),
                      (False,config.CONFIG['paths']['disliked_songs'])
                     ]:
    ids = []
    for song in os.listdir(path):
      id = song.split()[0]
      spath = os.path.join(path, song)
      if id not in mel_cache:
        mel_cache.set_file(id, spath)
      ids.append(id)
      os.remove(spath)
    songs.append(ids, liked)
  print 'Done!'

def edit_config():
  config.edit()
  print 'When you\'re done editing, press enter.\n'
  raw_input(config.CONFIG['prompt'] + '...')
  config.reload()
  print 'Config reloaded!\n'

def manage_cache():
  print ' - Manage Cache -'
  print ''
  print 'There are ' + str(len(mel_cache)) + ' song(s) in the cache.'
  print 'Clear the cache? (y)es or (n)o'
  print ''
  do_clear = raw_input(config.CONFIG['prompt']).upper().startswith('Y')
  if do_clear:
    print 'Clearing...'
    mel_cache.clear()
    print 'Done!'

if __name__ == '__main__':
  main_menu()
