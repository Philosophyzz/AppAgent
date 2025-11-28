const createBtn = document.getElementById('createBtn');
const searchInput = document.getElementById('searchInput');
const dataArea = document.getElementById('dataArea');
const exportBtn = document.getElementById('exportBtn');

let notes = JSON.parse(localStorage.getItem('notes') || '[]');

function renderNotes(notesToRender) {
    dataArea.innerHTML = '';
    notesToRender.forEach(note => {
        const noteDiv = document.createElement('div');
        noteDiv.className = 'note';
        noteDiv.innerHTML = `
            <h3>${note.title}</h3>
            <p>${note.content}</p>
            <span>${note.date}</span>
            <button class="deleteBtn">删除</button>
        `;
        dataArea.appendChild(noteDiv);
    });
}

createBtn.addEventListener('click', () => {
    const title = prompt('请输入笔记标题：');
    const content = prompt('请输入笔记内容：');
    if (title && content) {
        const newNote = {
            title,
            content,
            date: new Date().toLocaleString()
        };
        notes.push(newNote);
        localStorage.setItem('notes', JSON.stringify(notes));
        renderNotes(notes);
    }
});

searchInput.addEventListener('input', () => {
    const query = searchInput.value.toLowerCase();
    const filteredNotes = notes.filter(note => 
        note.title.toLowerCase().includes(query) || 
        note.content.toLowerCase().includes(query)
    );
    renderNotes(filteredNotes);
});

exportBtn.addEventListener('click', () => {
    const blob = new Blob([JSON.stringify(notes, null, 2)], {type: 'application/json'});
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'notes.json';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
});

dataArea.addEventListener('click', function(e) {
    if (e.target.classList.contains('deleteBtn')) {
        const note = e.target.closest('.note');
        const index = Array.from(dataArea.children).indexOf(note);
        notes.splice(index, 1);
        localStorage.setItem('notes', JSON.stringify(notes));
        renderNotes(notes);
    }
});

window.onload = () => {
    renderNotes(notes);
};