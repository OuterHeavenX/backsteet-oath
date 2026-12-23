extends Object
## Sounds in the browser version (loaded by audio_service.gd). There the engine plays every sound as a "sample": unpacked as a
## whole and played by the browser itself. Its JavaScript for that (4.7.2, platform/web/js/libs/library_godot_audio.js) has weak
## points that a game with long songs feels, above all on a tablet. `repair` mends them in the running page:
##   - a sound is copied twice whenever it starts, 60 MB for a song: one buffer can feed any number of players
##   - "go on" to a sound that is not standing still begins it again, and the first one, forgotten, begins it once more at its end
##   - a loop begins anew only when the page has heard that it has ended, which is a gap: the browser can loop to the sample
##   - a song begun in its middle loops to that place, not to its beginning
##   - after a pause a song's position is wrong, at its start it runs a second late, and it costs 375 messages a second per sound
## If a later engine looks different inside, nothing is touched and the sounds play as the engine has them.
## Test: tools/webtest/sound_test.js

const REPAIR := """(function () {
	try {
		var G = GodotAudio, S = G.Sample.prototype, N = G.SampleNode.prototype;
		var needed = [S.getAudioBuffer, N.getSample, N.connect, N.start, N.pause, N._addEndedListener, N._syncPlaybackRate, N.setPitchScale, N.connectPositionWorklet, N.getPlaybackPosition];
		if (needed.some(function (f) { return typeof f !== 'function'; })) return 'as_the_engine_has_them';
		S.getAudioBuffer = function () {
			if (!this._audioBuffer) throw new Error('an empty sound');
			return this._audioBuffer;
		};
		var now = function () { return G.ctx ? G.ctx.currentTime : 0; };  // (no clock any more while the game shuts down)
		N._mark = function (at) { this._at = at; this._since = now(); };
		N._go = function (at) {
			this._source.loop = this.getSample().loopMode === 'forward';
			this._long = this._source.buffer.duration;
			this._source.start(this.startTime, at);
			this.isStarted = true;
			this._mark(at);
		};
		N.start = function () { if (!this.isStarted) this._go(this.offset); };
		N.getPlaybackPosition = function () {
			if (!this.isStarted) return this.offset;
			var at = this._at;
			if (!this.isPaused) at += (now() - this._since) * this._playbackRate * this._pitchScale;
			return this._source && this._source.loop && this._long > 0 ? at % this._long : at;
		};
		N.setPitchScale = function (val) {
			if (this.isStarted && !this.isPaused) this._mark(this.getPlaybackPosition());
			this._pitchScale = val;
			this._syncPlaybackRate();
		};
		N.pause = function (on) {
			if (on === undefined) on = true;
			if (on && this.isStarted && !this.isPaused) {
				this._at = this.getPlaybackPosition();
				this.isPaused = true;
				this._source.stop();
			} else if (!on && this.isPaused) {
				this._source.removeEventListener('ended', this._onended);
				this._source.disconnect();
				this._onended = null;
				this._source = G.ctx.createBufferSource();
				this._source.buffer = this.getSample().getAudioBuffer();
				this._syncPlaybackRate();
				for (var bus of this._sampleNodeBuses.values()) this.connect(bus.getInputNode());
				this._addEndedListener();
				this.isPaused = false;
				this._go(this._at);
			}
		};
		N.connectPositionWorklet = async function (start) { if (start && !this.isCanceled) this.start(); };
		return 'mended';
	} catch (e) { return 'as_the_engine_has_them'; }
})()"""

static func repair() -> void:
	LoadMarks.note("sounds_" + str(JavaScriptBridge.eval(REPAIR, false)))

## Lets go of the unpacked form of a sound; the next time it is played it is unpacked again.
static func forget(stream: AudioStream) -> void:
	JavaScriptBridge.eval("(function(){try{var s=GodotAudio.Sample.getSampleOrNull('%d');if(s)s.clear();}catch(e){}})()" % stream.get_instance_id(), false)

## For the browser tests: how many sounds the page holds unpacked, and how many MB that is.
static func in_memory() -> String:
	return str(JavaScriptBridge.eval("(function(){try{var n=0,b=0;GodotAudio.samples.forEach(function(s){n++;if(s._audioBuffer)b+=s._audioBuffer.length*8;});return n+'/'+Math.round(b/1048576)+'MB';}catch(e){return String(e);}})()", false))
