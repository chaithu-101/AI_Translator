const videoInput = document.getElementById('videoInput');
const dropZone = document.getElementById('dropZone');
const browseButton = document.getElementById('browseButton');
const fileDetails = document.getElementById('fileDetails');
const fileName = document.getElementById('fileName');
const fileSize = document.getElementById('fileSize');
const previewWrap = document.getElementById('previewWrap');
const videoPreview = document.getElementById('videoPreview');
const removeFile = document.getElementById('removeFile');
const translateButton = document.getElementById('translateButton');
const emptyState = document.getElementById('emptyState');
const progressState = document.getElementById('progressState');
const completeState = document.getElementById('completeState');
const progressFill = document.getElementById('progressFill');
const progressPercent = document.getElementById('progressPercent');
const progressTitle = document.getElementById('progressTitle');
const progressMessage = document.getElementById('progressMessage');
const resetDemo = document.getElementById('resetDemo');

const API_URL = 'http://127.0.0.1:8000';

let selectedFile = null;
let previewUrl = null;

function formatSize(bytes) {
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(0)} KB`;
    return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

function setFile(file) {
    if (!file) return;

    const allowed = ['video/mp4', 'video/quicktime', 'video/webm'];

    if (!allowed.includes(file.type)) {
        alert('Please select an MP4, MOV, or WEBM video.');
        return;
    }

    selectedFile = file;

    fileName.textContent = file.name;
    fileSize.textContent = formatSize(file.size);

    fileDetails.classList.remove('hidden');
    dropZone.classList.add('hidden');
    previewWrap.classList.remove('hidden');

    if (previewUrl) URL.revokeObjectURL(previewUrl);

    previewUrl = URL.createObjectURL(file);
    videoPreview.src = previewUrl;
}

function clearFile() {
    selectedFile = null;
    videoInput.value = '';

    fileDetails.classList.add('hidden');
    previewWrap.classList.add('hidden');
    dropZone.classList.remove('hidden');

    videoPreview.pause();
    videoPreview.removeAttribute('src');
    videoPreview.load();

    if (previewUrl) URL.revokeObjectURL(previewUrl);

    previewUrl = null;
}

browseButton.addEventListener('click', event => {
    event.stopPropagation();
    videoInput.click();
});

dropZone.addEventListener('click', () => videoInput.click());

dropZone.addEventListener('keydown', event => {
    if (event.key === 'Enter' || event.key === ' ') {
        videoInput.click();
    }
});

videoInput.addEventListener('change', () => {
    setFile(videoInput.files[0]);
});

removeFile.addEventListener('click', clearFile);

['dragenter', 'dragover'].forEach(type => {
    dropZone.addEventListener(type, event => {
        event.preventDefault();
        dropZone.classList.add('dragover');
    });
});

['dragleave', 'drop'].forEach(type => {
    dropZone.addEventListener(type, event => {
        event.preventDefault();
        dropZone.classList.remove('dragover');
    });
});

dropZone.addEventListener('drop', event => {
    setFile(event.dataTransfer.files[0]);
});

function showStep(activeIndex) {
    const ids = [
        'stepUpload',
        'stepSpeech',
        'stepTranslate',
        'stepExport'
    ];

    ids.forEach((id, index) => {
        const element = document.getElementById(id);

        element.classList.toggle('active', index === activeIndex);
        element.classList.toggle('done', index < activeIndex);
    });
}

// REAL VIDEO UPLOAD
translateButton.addEventListener('click', async () => {

    if (!selectedFile) {
        alert('Please upload a video first.');
        return;
    }

    const sourceLanguage =
        document.getElementById('sourceLanguage').value;

    const targetLanguage =
        document.getElementById('targetLanguage').value;

    if (sourceLanguage === targetLanguage) {
        alert('Choose two different languages.');
        return;
    }

    emptyState.classList.add('hidden');
    completeState.classList.add('hidden');
    progressState.classList.remove('hidden');

    translateButton.disabled = true;

    progressFill.style.width = '0%';
    progressPercent.textContent = '0%';
    progressTitle.textContent = 'Uploading video...';
    progressMessage.textContent = 'Sending your video to the server...';

    showStep(0);

    const formData = new FormData();

    formData.append('file', selectedFile);

    try {

        const result = await new Promise((resolve, reject) => {

            const xhr = new XMLHttpRequest();

            xhr.open('POST', `${API_URL}/upload`);

            xhr.upload.addEventListener('progress', event => {

                if (event.lengthComputable) {

                    const percent = Math.round(
                        (event.loaded / event.total) * 100
                    );

                    progressFill.style.width = `${percent}%`;
                    progressPercent.textContent = `${percent}%`;

                    progressMessage.textContent =
                        'Uploading video to AI Translator...';
                }
            });

            xhr.onload = () => {

                let response;

                try {
                    response = JSON.parse(xhr.responseText);
                } catch {
                    reject(new Error('Invalid server response.'));
                    return;
                }

                if (xhr.status >= 200 && xhr.status < 300) {
                    resolve(response);
                } else {
                    reject(new Error(
                        response.detail || 'Video upload failed.'
                    ));
                }
            };

            xhr.onerror = () => {
                reject(new Error(
                    'Cannot connect to backend. Check whether FastAPI is running.'
                ));
            };

            xhr.send(formData);
        });

        progressFill.style.width = '100%';
        progressPercent.textContent = '100%';

        progressTitle.textContent = 'Upload successful!';
        progressMessage.textContent =
            `Saved as ${result.filename}. AI translation is not connected yet.`;

        showStep(0);

        alert(
            'Video uploaded successfully!\n\n' +
            'Filename: ' + result.filename +
            '\n\nNext, we will connect the AI translation pipeline.'
        );

    } catch (error) {

        progressTitle.textContent = 'Upload failed';
        progressMessage.textContent = error.message;

        alert(error.message);

    } finally {

        translateButton.disabled = false;

    }
});

resetDemo.addEventListener('click', () => {

    completeState.classList.add('hidden');
    progressState.classList.add('hidden');
    emptyState.classList.remove('hidden');

    progressFill.style.width = '0%';
    progressPercent.textContent = '0%';

    showStep(-1);
});

document.getElementById('sourceLanguage').addEventListener(
    'change',
    event => {

        const target =
            document.getElementById('targetLanguage');

        if (event.target.value === target.value) {

            target.value =
                target.querySelector(
                    'option:not([value="' + event.target.value + '"])'
                )?.value || 'te';
        }
    }
);