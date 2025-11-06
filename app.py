from tempfile import mkstemp
import base64
import json
import os
import subprocess

from bottle import route, run, request, response
import pyxel

pyxel.init(16, 16)


def parse(mml):
    if not mml:
        raise ValueError

    tracks = {}
    MML_PREFIX = 'MML#'

    for _l in mml.strip().splitlines():
        _track = line = ''
        _l = _l.strip()
        try:
            if _l.startswith(MML_PREFIX):
                _track, line = _l.split(' ', maxsplit=1)
            else:
                _track = MML_PREFIX + '0'
                line = _l
        except ValueError:
            pass

        # parse
        if _track.upper().startswith(MML_PREFIX):
            track = _track.upper().removeprefix(MML_PREFIX)
            if track.isnumeric():
                track = int(track)
            else:
                track = 0
        else:
            track = 0

        if track not in tracks:
            tracks[track] = []
        tracks[track].append(line)

    # entry sounds
    for track in tracks:
        pyxel.sounds[track].mml(' '.join(tracks[track]))

    # mixup
    pyxel.musics[0].set([0], [1], [2], [3])
    sec = pyxel.sounds[0].total_sec()
    # get temporary filename
    _, outfile = mkstemp()
    os.unlink(outfile)
    # save wav
    pyxel.musics[0].save(outfile, sec)
    # wav to mp3
    subprocess.run(f'ffmpeg -v 0 -y -i {outfile}.wav {outfile}.mp3'.split())
    os.unlink(f'{outfile}.wav')
    # base64 encode mp3
    with open(f'{outfile}.mp3', 'rb') as fd:
        binary_file_data = fd.read()
        base64_encoded_data = base64.b64encode(binary_file_data)
        base64_output = base64_encoded_data.decode('utf-8')
    os.unlink(f'{outfile}.mp3')
    return base64_output


@route('/mml', method='POST')
def main():
    """
    input: {"mml": mml}
    return:  {'status': 'ok', 'data': base64 encoded data}
    """
    data = request.json
    if not data:
        response.status = 400
        return {'error': 'Invalid JSON payload.'}

    print(json.dumps(data, indent=2, ensure_ascii=False))
    mml = data.get('mml')
    encoded_data = parse(mml)

    response.status = 200
    return {'status': 'ok', 'data': encoded_data}


run(host='0.0.0.0', port=15678)
