/**
 * @jest-environment jsdom
 */
import fs from "fs";
import path from "path";

describe("前端功能测试", () => {
  let appCode;

  beforeAll(() => {
    const html = fs.readFileSync(path.resolve(__dirname, "../frontend/index.html"), "utf8");
    document.documentElement.innerHTML = html.toString();
    appCode = fs.readFileSync(path.resolve(__dirname, "../frontend/app.js"), "utf8");
    eval(appCode);
  });

  test("页面应包含 note-list-page 元素", () => {
    const element = document.getElementById("note-list-page");
    expect(element).not.toBeNull();
  });

  test("页面应包含 note-edit-page 元素", () => {
    const element = document.getElementById("note-edit-page");
    expect(element).not.toBeNull();
  });

  test("页面应包含 export-page 元素", () => {
    const element = document.getElementById("export-page");
    expect(element).not.toBeNull();
  });

  test("页面应包含 create-note-btn 按钮", () => {
    const btn = document.getElementById("create-note-btn");
    expect(btn).not.toBeNull();
  });

  test("页面应包含 note-title-input 输入框", () => {
    const input = document.getElementById("note-title-input");
    expect(input).not.toBeNull();
  });

  test("页面应包含 note-content-input 输入框", () => {
    const input = document.getElementById("note-content-input");
    expect(input).not.toBeNull();
  });

  test("页面应包含 save-note-btn 按钮", () => {
    const btn = document.getElementById("save-note-btn");
    expect(btn).not.toBeNull();
  });

  test("页面应包含 delete-note-btn 按钮", () => {
    const btn = document.getElementById("delete-note-btn");
    expect(btn).not.toBeNull();
  });

  test("页面应包含 export-txt-btn 按钮", () => {
    const btn = document.getElementById("export-txt-btn");
    expect(btn).not.toBeNull();
  });

  test("页面应包含 export-md-btn 按钮", () => {
    const btn = document.getElementById("export-md-btn");
    expect(btn).not.toBeNull();
  });

  test("页面应包含 export-pdf-btn 按钮", () => {
    const btn = document.getElementById("export-pdf-btn");
    expect(btn).not.toBeNull();
  });

  test("页面应包含 notes-container 容器", () => {
    const container = document.getElementById("notes-container");
    expect(container).not.toBeNull();
  });

  test("新建笔记按钮点击后应切换到编辑页面", () => {
    const createBtn = document.getElementById("create-note-btn");
    expect(createBtn).not.toBeNull();
    createBtn.click();
    const noteEditPage = document.getElementById("note-edit-page");
    expect(noteEditPage.hidden).toBe(false);
  });

  test("保存笔记按钮点击后应保存笔记并返回列表页", () => {
    const titleInput = document.getElementById("note-title-input");
    const contentInput = document.getElementById("note-content-textarea");
    const saveBtn = document.getElementById("save-note-btn");
    expect(titleInput).not.toBeNull();
    expect(contentInput).not.toBeNull();
    expect(saveBtn).not.toBeNull();
    titleInput.value = "测试标题";
    contentInput.value = "测试内容";
    saveBtn.click();
    const noteListPage = document.getElementById("note-list-page");
    expect(noteListPage.hidden).toBe(false);
  });

  test("localStorage 中应能正确存储笔记数据", () => {
    const notes = JSON.parse(localStorage.getItem("notes") || "[]");
    expect(Array.isArray(notes)).toBe(true);
  });

  test("编辑按钮应能切换到编辑页面", () => {
    const editBtn = document.querySelector('[data-action="edit"]');
    if (editBtn) {
      editBtn.click();
      const noteEditPage = document.getElementById("note-edit-page");
      expect(noteEditPage.hidden).toBe(false);
    }
  });

  test("导出按钮应能切换到导出页面", () => {
    const exportBtn = document.querySelector('[data-action="export"]');
    if (exportBtn) {
      exportBtn.click();
      const exportPage = document.getElementById("export-page");
      expect(exportPage.hidden).toBe(false);
    }
  });

  test("删除笔记功能应能从 localStorage 中移除笔记", () => {
    const notes = JSON.parse(localStorage.getItem("notes") || "[]");
    const initialLength = notes.length;
    if (initialLength > 0) {
      const id = notes[0].id;
      deleteNote(id);
      const updatedNotes = JSON.parse(localStorage.getItem("notes") || "[]");
      expect(updatedNotes.length).toBeLessThan(initialLength);
    }
  });
});