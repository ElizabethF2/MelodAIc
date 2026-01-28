function doGet(e) {
  ai_playlist_id = 'PLbtm57rgE5TgA';
  password = 'btm57rgE5TgA';



  try
  {
    if (e.parameters['p'] != password)
    {
      res = 'Error - Invalid Password'
    }
    else
    {
      id = e.parameters['id'];
      r = { snippet: { playlistId: ai_playlist_id, resourceId: { videoId: id, kind: 'youtube#video'} } };
      YouTube.PlaylistItems.insert(r, 'snippet');
      res = 'OK';
    }
  }
  catch(e)
  {
    res = 'Error - ' + e
  }

  return ContentService.createTextOutput(res);
}
