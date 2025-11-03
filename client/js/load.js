const DEFAULT_API_PORT = "5000";

function resolveApiBase() {
	const explicit = window.__MUSEE_API_BASE__;
	if (explicit) {
		return explicit;
	}

	if (window.location && window.location.protocol.startsWith("http")) {
		const protocol = window.location.protocol;
		const hostname = window.location.hostname || "127.0.0.1";
		let port = window.location.port;
		if (!port) {
			port = DEFAULT_API_PORT;
		} else if (port === "8080") {
			port = DEFAULT_API_PORT;
		}
		return `${protocol}//${hostname}:${port}`;
	}

	return `http://127.0.0.1:${DEFAULT_API_PORT}`;
}

const API_BASE = resolveApiBase();

function loadJSON (url, callback) {
	var xobj = new XMLHttpRequest();
	xobj.overrideMimeType("application/json");
	const requestUrl = url.startsWith("http") ? url : API_BASE + url;
	xobj.open('GET', requestUrl, true); // Replace 'my_data' with the path to your file
	xobj.onreadystatechange = function () {
		if (xobj.readyState == 4 && xobj.status == "200") {
			// Required use of an anonymous callback as .open will NOT return a value but simply returns undefined in asynchronous mode
			callback(xobj.responseText);
			//callback(xobj.responseJSON);
		}
	};
	//xobj.responseType = 'json';
	xobj.send(null);
}


function loadSound(scene, name, uri, vol, spatial){
	var son = new BABYLON.Sound(
		name,
		soundUriBase + uri,
		scene,
		function(){},
		{loop: false ,
		 autoplay: false,
		 spatialSound: spatial}) ;
		son.distanceModel = "exponential";
		son.setVolume(maxVolume)
		return son
}

export {loadJSON, API_BASE};
