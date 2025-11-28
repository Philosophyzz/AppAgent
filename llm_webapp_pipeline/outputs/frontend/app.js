(() => {
  'use strict';

  const noteListContainer = document.querySelector('[data-role="note-list-container"]');
  const noteListPage = document.getElementById('note-list-page');
  const noteEditorPage = document.getElementById('note-editor-page');
  const exportPage = document.getElementById('export-page');
  const newNoteBtn = document.getElementById('new-note-btn');
  const saveNoteBtn = document.getElementById('save-note-btn');
  const deleteNoteBtn = document.getElementById('delete-note-btn');
  const exportBtn = document.getElementById('export-btn');
  const noteTitleInput = document.getElementById('note-title-input');
  const noteContentTextarea = document.getElementById('note-content-textarea');
  const exportFormat = document.getElementById('export-format');

  let currentNoteId = null;
  let notes = JSON.parse(localStorage.getItem('notes')) || [];

  function renderNoteList() {
    if (!noteListContainer) return;
    noteListContainer.innerHTML = '';
    notes.forEach(note => {
      const noteEl = document.createElement('div');
      noteEl.className = 'note-item';
      noteEl.innerHTML = `
        <h3>${escapeHtml(note.title)}</h3>
        <p>${escapeHtml(note.content.substring(0, 100))}${note.content.length > 100 ? '...' : ''}</p>
        <p class="timestamp">创建: ${new Date(note.created_at).toLocaleString()}</p>
        <p class="timestamp">更新: ${new Date(note.updated_at).toLocaleString()}</p>
        <button data-action="edit" data-id="${note.id}">编辑</button>
        <button data-action="delete" data-id="${note.id}">删除</button>
      `;
      noteListContainer.appendChild(noteEl);
    });
  }

  function renderEditor(noteId) {
    if (!noteEditorPage || !noteTitleInput || !noteContentTextarea) return;
    const note = notes.find(n => n.id === noteId);
    if (note) {
      noteTitleInput.value = note.title;
      noteContentTextarea.value = note.content;
      currentNoteId = noteId;
      noteEditorPage.style.display = 'block';
      noteListPage.style.display = 'none';
      exportPage.style.display = 'none';
    }
  }

  function saveNote() {
    if (!noteTitleInput || !noteContentTextarea) return;
    const title = noteTitleInput.value.trim();
    const content = noteContentTextarea.value.trim();
    if (!title || !content) {
      alert('标题和内容不能为空');
      return;
    }
    const now = new Date().toISOString();
    if (currentNoteId) {
      const index = notes.findIndex(n => n.id === currentNoteId);
      if (index !== -1) {
        notes[index].title = title;
        notes[index].content = content;
        notes[index].updated_at = now;
      }
    } else {
      const newNote = {
        id: Date.now().toString(),
        title,
        content,
        created_at: now,
        updated_at: now
      };
      notes.push(newNote);
    }
    localStorage.setItem('notes', JSON.stringify(notes));
    renderNoteList();
    noteEditorPage.style.display = 'none';
    noteListPage.style.display = 'block';
  }

  function deleteNote(id) {
    if (!confirm('确定要删除该笔记吗？')) return;
    notes = notes.filter(note => note.id !== id);
    localStorage.setItem('notes', JSON.stringify(notes));
    renderNoteList();
    if (currentNoteId === id) {
      noteEditorPage.style.display = 'none';
      noteListPage.style.display = 'block';
    }
  }

  function exportNote() {
    if (!exportFormat) return;
    const format = exportFormat.value;
    const note = notes.find(n => n.id === currentNoteId);
    if (!note) return;
    let blobContent = '';
    switch (format) {
      case 'txt':
        blobContent = note.content;
        break;
      case 'md':
        blobContent = `# ${note.title}\n\n${note.content}`;
        break;
      case 'pdf':
        alert('PDF导出功能暂未实现');
        return;
      default:
        return;
    }
    const blob = new Blob([blobContent], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${note.title}.${format}`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  }

  function showExportPage() {
    if (!exportPage || !noteEditorPage) return;
    exportPage.style.display = 'block';
    noteEditorPage.style.display = 'none';
    noteListPage.style.display = 'none';
  }

  function switchToEditorPage() {
    if (!noteEditorPage || !noteListPage) return;
    noteEditorPage.style.display = 'block';
    noteListPage.style.display = 'none';
    exportPage.style.display = 'none';
  }

  function switchToListPage() {
    if (!noteListPage || !noteEditorPage) return;
    noteListPage.style.display = 'block';
    noteEditorPage.style.display = 'none';
    exportPage.style.display = 'none';
  }

  function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
  }

  function init() {
    renderNoteList();
    if (newNoteBtn) newNoteBtn.addEventListener('click', () => {
      currentNoteId = null;
      noteTitleInput.value = '';
      noteContentTextarea.value = '';
      switchToEditorPage();
    });
    if (saveNoteBtn) saveNoteBtn.addEventListener('click', saveNote);
    if (deleteNoteBtn) deleteNoteBtn.addEventListener('click', () => {
      if (currentNoteId) deleteNote(currentNoteId);
    });
    if (exportBtn) exportBtn.addEventListener('click', exportNote);
    if (noteListContainer) noteListContainer.addEventListener('click', (e) => {
      const action = e.target.dataset.action;
      const id = e.target.dataset.id;
      if (action === 'edit' && id) renderEditor(id);
      if (action === 'delete' && id) deleteNote(id);
    });
  }

  init();
})();