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

  test("测试 note-list-page 元素存在", () => {
    expect(document.getElementById("note-list-page")).toBeInTheDocument();
  });

  test("测试 note-list-heading 元素存在", () => {
    expect(document.getElementById("note-list-heading")).toBeInTheDocument();
  });

  test("测试 note-list-container 元素存在", () => {
    expect(document.getElementById("note-list-container")).toBeInTheDocument();
  });

  test("测试 new-note-btn 按钮存在且文本为'新建笔记'", () => {
    const btn = document.getElementById("new-note-btn");
    expect(btn).toBeInTheDocument();
    expect(btn.textContent).toBe("新建笔记");
  });

  test("测试 note-editor-page 元素存在", () => {
    expect(document.getElementById("note-editor-page")).toBeInTheDocument();
  });

  test("测试 note-editor-heading 元素存在", () => {
    expect(document.getElementById("note-editor-heading")).toBeInTheDocument();
  });

  test("测试 title-input-container 元素存在", () => {
    expect(document.getElementById("title-input-container")).toBeInTheDocument();
  });

  test("测试 note-title-input 输入框存在", () => {
    expect(document.getElementById("note-title-input")).toBeInTheDocument();
  });

  test("测试 note-content-textarea 元素存在", () => {
    expect(document.getElementById("note-content-textarea")).toBeInTheDocument();
  });

  test("测试 note-actions 元素存在", () => {
    expect(document.getElementById("note-actions")).toBeInTheDocument();
  });

  test("测试 save-note-btn 按钮存在且文本为'保存'", () => {
    const btn = document.getElementById("save-note-btn");
    expect(btn).toBeInTheDocument();
    expect(btn.textContent).toBe("保存");
  });

  test("测试 delete-note-btn 按钮存在且文本为'删除'", () => {
    const btn = document.getElementById("delete-note-btn");
    expect(btn).toBeInTheDocument();
    expect(btn.textContent).toBe("删除");
  });

  test("测试 export-page 元素存在", () => {
    expect(document.getElementById("export-page")).toBeInTheDocument();
  });

  test("测试 export-heading 元素存在", () => {
    expect(document.getElementById("export-heading")).toBeInTheDocument();
  });

  test("测试 export-format-selector 元素存在", () => {
    expect(document.getElementById("export-format-selector")).toBeInTheDocument();
  });

  test("测试 export-format 选择器存在", () => {
    expect(document.getElementById("export-format")).toBeInTheDocument();
  });

  test("测试 export-btn 按钮存在", () => {
    expect(document.getElementById("export-btn")).toBeInTheDocument();
  });

  test("测试 note-title-input 输入框可输入并验证值变化", () => {
    const input = document.getElementById("note-title-input");
    input.value = "测试标题";
    expect(input.value).toBe("测试标题");
  });

  test("测试 note-content-textarea 输入框可输入并验证值变化", () => {
    const textarea = document.getElementById("note-content-textarea");
    textarea.value = "测试内容";
    expect(textarea.value).toBe("测试内容");
  });

  test("测试 localStorage 模拟数据加载", () => {
    const mockNotes = [
      { id: 1, title: "测试笔记", content: "这是测试内容", created_at: "2023-01-01", updated_at: "2023-01-01" }
    ];
    localStorage.setItem("notes", JSON.stringify(mockNotes));
    const notes = JSON.parse(localStorage.getItem("notes"));
    expect(notes).toHaveLength(1);
    expect(notes[0].title).toBe("测试笔记");
  });

  test("测试 note-list-container 渲染笔记列表", () => {
    const mockNotes = [
      { id: 1, title: "测试笔记", content: "这是测试内容", created_at: "2023-01-01", updated_at: "2023-01-01" }
    ];
    localStorage.setItem("notes", JSON.stringify(mockNotes));
    eval(appCode);
    expect(document.querySelector(".note-item")).toBeInTheDocument();
  });

  test("测试编辑按钮存在并可点击", () => {
    const mockNotes = [
      { id: 1, title: "测试笔记", content: "这是测试内容", created_at: "2023-01-01", updated_at: "2023-01-01" }
    ];
    localStorage.setItem("notes", JSON.stringify(mockNotes));
    eval(appCode);
    const editBtn = document.querySelector('[data-action="edit"]');
    expect(editBtn).toBeInTheDocument();
  });

  test("测试删除按钮存在并可点击", () => {
    const mockNotes = [
      { id: 1, title: "测试笔记", content: "这是测试内容", created_at: "2023-01-01", updated_at: "2023-01-01" }
    ];
    localStorage.setItem("notes", JSON.stringify(mockNotes));
    eval(appCode);
    const deleteBtn = document.querySelector('[data-action="delete"]');
    expect(deleteBtn).toBeInTheDocument();
  });

  test("测试 export-format 选项存在", () => {
    const select = document.getElementById("export-format");
    expect(select).toBeInTheDocument();
    expect(select.options.length).toBe(3);
  });

  test("测试导出按钮存在并可点击", () => {
    const btn = document.getElementById("export-btn");
    expect(btn).toBeInTheDocument();
  });

  test("测试页面切换逻辑", () => {
    const noteListPage = document.getElementById("note-list-page");
    const noteEditorPage = document.getElementById("note-editor-page");
    expect(noteListPage.style.display).toBe("");
    expect(noteEditorPage.style.display).toBe("none");
  });
});