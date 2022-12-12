import moment from "moment";

export function downloadCanvas(canvas, keepTransparency, filename) {
    let tempCanvas = document.createElement("canvas");
    tempCanvas.width = canvas.width;
    tempCanvas.height = canvas.height;

    let tempCanvasContext = tempCanvas.getContext("2d");
    if (!keepTransparency) {
        tempCanvasContext.fillStyle = "#ffffff";
        tempCanvasContext.fillRect(0, 0, tempCanvas.width, tempCanvas.height);
    }

    let tempImage = document.createElement("img");
    tempImage.onload = function() {
        tempCanvasContext.drawImage(tempImage, 0, 0);
        let tempLink = document.createElement("a");
        tempLink.setAttribute("download", filename);
        tempLink.href = tempCanvas.toDataURL("image/png");
        tempLink.click();
    };
    tempImage.src = canvas.toDataURL("image/png");
}

export function openInNewTab(href) {
  Object.assign(document.createElement('a'), {
    target: '_blank',
    href,
  }).click();
}

export function virtualLinkTag(href) {
  Object.assign(document.createElement('a'), {
    href,
  }).click();
}


export function formatDateTime(dt) {
    return moment(dt).format('YYYY-MM-DD 00:00:00')
}

export function playMeasureStartedTone() {
    try {
        return new Audio('/static/media/measure-sound.wav').play()
            .catch(function(e) { console.warn(e); });
    } catch (e) {
        console.warn('Failed to Play tone, disabled by client?');
    }
}

export function playMeasureUnderTone() {
    /* FIXME: cache the audio to avoird re-downloads. */
    return new Audio('/static/media/under.wav').play();
}

export function playMeasureOverTone() {
    /* FIXME: cache the audio to avoird re-downloads. */
    return new Audio('/static/media/over.wav').play();
}

export function calculatePreciseKFactor(baseKFactor, frequency, a, b) {
    let rv = baseKFactor + a * Math.pow(frequency / 1000000, b);

    console.log(rv);

    return Math.round(rv * 100) / 100; // Round to .00
}

export function thousandNumberFormat(value) {
    return value.toLocaleString().replace(/,/g, ' ');
}

export function downloadText(filename, text) {
    const element = document.createElement('a');
    element.setAttribute(
        'href',
        `data:text/plain;charset=utf-8,${encodeURIComponent(text)}`
    );
    element.setAttribute('download', filename);

    element.style.display = 'none';
    document.body.appendChild(element);

    element.click();

    document.body.removeChild(element);
}