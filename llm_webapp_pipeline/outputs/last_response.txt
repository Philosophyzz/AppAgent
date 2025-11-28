/**
 * @jest-environment jsdom
 */

import fs from "fs";
import path from "path";
import { TextEncoder, TextDecoder } from "util";
global.TextEncoder = TextEncoder;
global.TextDecoder = TextDecoder;
global.prompt = jest.fn(() => "mocked-input");
global.alert = jest.fn();
global.confirm = jest.fn(() => true);

describe("Note-App 集成功能测试", () => {
  let appCode;

  beforeAll(() => {
    const html = fs.readFileSync(path.resolve(__dirname, "../frontend/index.html"), "utf8");
    document.documentElement.innerHTML = html.toString();
    appCode = fs.readFileSync(path.resolve(__dirname, "../frontend/app.js"), "utf8");
    eval(appCode);
  });

  test("页面结构完整性检查", () => {
    expect(document.getElementById("note-list-page")).not.toBeNull();
    expect(document.getElementById("note-list-heading")).not.toBeNull();
    expect(document.getElementById("note-list-container")).not.toBeNull();
    expect(document.getElementById("new-note-btn")).not.toBeNull();
    expect(document.getElementById("note-editor-page")).not.toBeNull();
    expect(document.getElementById("note-editor-heading")).not.toBeNull();
    expect(document.getElementById("title-input-container")).not.toBeNull();
    expect(document.getElementById("note-title-input")).not.toBeNull();
    expect(document.getElementById("note-content-textarea")).not.toBeNull();
    expect(document.getElementById("note-actions")).not.toBeNull();
    expect(document.getElementById("save-note-btn")).not.toBeNull();
    expect(document.getElementById("delete-note-btn")).not.toBeNull();
    expect(document.getElementById("export-page")).not.toBeNull();
    expect(document.getElementById("export-heading")).not.toBeNull();
    expect(document.getElementById("export-format-selector")).not.toBeNull();
    expect(document.getElementById("export-format")).not.toBeNull();
    expect(document.getElementById("export-btn")).not.toBeNull();
  });

  test("新建并保存笔记", () => {
    const newNoteBtn = document.getElementById("new-note-btn");
    expect(newNoteBtn).not.toBeNull();
    newNoteBtn.click();

    const titleInput = document.getElementById("note-title-input");
    const contentTextarea = document.getElementById("note-content-textarea");
    const saveBtn = document.getElementById("save-note-btn");

    expect(titleInput).not.toBeNull();
    expect(contentTextarea).not.toBeNull();
    expect(saveBtn).not.toBeNull();

    titleInput.value = "测试笔记";
    contentTextarea.value = "这是测试内容";
    saveBtn.click();

    const savedNotes = JSON.parse(localStorage.getItem("notes"));
    expect(savedNotes).toHaveLength(1);
    expect(savedNotes[0].title).toBe("测试笔记");
    expect(savedNotes[0].content).toBe("这是测试内容");
  });

  test("编辑并更新笔记", () => {
    const noteItems = document.querySelectorAll(".note-item");
    expect(noteItems).toHaveLength(1);

    const editBtn = noteItems[0].querySelector('[data-action="edit"]');
    expect(editBtn).not.toBeNull();
    editBtn.click();

    const titleInput = document.getElementById("note-title-input");
    const contentTextarea = document.getElementById("note-content-textarea");
    const saveBtn = document.getElementById("save-note-btn");

    expect(titleInput).not.toBeNull();
    expect(contentTextarea).not.toBeNull();
    expect(saveBtn).not.toBeNull();

    titleInput.value = "更新后的标题";
    contentTextarea.value = "更新后的内容";
    saveBtn.click();

    const updatedNotes = JSON.parse(localStorage.getItem("notes"));
    expect(updatedNotes[0].title).toBe("更新后的标题");
    expect(updatedNotes[0].content).toBe("更新后的内容");
  });

  test("删除笔记（含确认弹窗）", () => {
    const noteItems = document.querySelectorAll(".note-item");
    expect(noteItems).toHaveLength(1);

    const deleteBtn = noteItems[0].querySelector('[data-action="delete"]');
    expect(deleteBtn).not.toBeNull();
    deleteBtn.click();

    const confirmYesBtn = document.getElementById("confirm-yes-btn");
    expect(confirmYesBtn).not.toBeNull();
    confirmYesBtn.click();

    const updatedNotes = JSON.parse(localStorage.getItem("notes"));
    expect(updatedNotes).toHaveLength(0);
  });

  test("导出笔记为 .txt 格式", () => {
    const newNoteBtn = document.getElementById("new-note-btn");
    expect(newNoteBtn).not.toBeNull();
    newNoteBtn.click();

    const titleInput = document.getElementById("note-title-input");
    const contentTextarea = document.getElementById("note-content-textarea");
    const saveBtn = document.getElementById("save-note-btn");

    titleInput.value = "导出测试笔记";
    contentTextarea.value = "这是导出内容";
    saveBtn.click();

    const exportBtn = document.getElementById("export-btn");
    expect(exportBtn).not.toBeNull();
    exportBtn.click();

    const exportFormatSelect = document.getElementById("export-format");
    expect(exportFormatSelect).not.toBeNull();
    exportFormatSelect.value = "txt";
    exportBtn.click();

    expect(alert).toHaveBeenCalledWith("导出成功");
  });

  test("导出笔记为 .md 格式", () => {
    const newNoteBtn = document.getElementById("new-note-btn");
    expect(newNoteBtn).not.toBeNull();
    newNoteBtn.click();

    const titleInput = document.getElementById("note-title-input");
    const contentTextarea = document.getElementById("note-content-textarea");
    const saveBtn = document.getElementById("save-note-btn");

    titleInput.value = "导出测试笔记";
    contentTextarea.value = "这是导出内容";
    saveBtn.click();

    const exportBtn = document.getElementById("export-btn");
    expect(exportBtn).not.toBeNull();
    exportBtn.click();

    const exportFormatSelect = document.getElementById("export-format");
    expect(exportFormatSelect).not.toBeNull();
    exportFormatSelect.value = "md";
    exportBtn.click();

    expect(alert).toHaveBeenCalledWith("导出成功");
  });

  test("导出笔记失败（无写入权限）", () => {
    const newNoteBtn = document.getElementById("new-note-btn");
    expect(newNoteBtn).not.toBeNull();
    newNoteBtn.click();

    const titleInput = document.getElementById("note-title-input");
    const contentTextarea = document.getElementById("note-content-textarea");
    const saveBtn = document.getElementById("save-note-btn");

    titleInput.value = "导出测试笔记";
    contentTextarea.value = "这是导出内容";
    saveBtn.click();

    const exportBtn = document.getElementById("export-btn");
    expect(exportBtn).not.toBeNull();
    exportBtn.click();

    const exportFormatSelect = document.getElementById("export-format");
    expect(exportFormatSelect).not.toBeNull();
    exportFormatSelect.value = "pdf";
    exportBtn.click();

    expect(alert).toHaveBeenCalledWith("导出失败");
  });

  test("保存笔记时未输入标题", () => {
    const newNoteBtn = document.getElementById("new-note-btn");
    expect(newNoteBtn).not.toBeNull();
    newNoteBtn.click();

    const titleInput = document.getElementById("note-title-input");
    const contentTextarea = document.getElementById("note-content-textarea");
    const saveBtn = document.getElementById("save-note-btn");

    titleInput.value = "";
    contentTextarea.value = "这是测试内容";
    saveBtn.click();

    expect(alert).toHaveBeenCalledWith("请输入标题");
  });

  test("保存笔记时未输入内容", () => {
    const newNoteBtn = document.getElementById("new-note-btn");
    expect(newNoteBtn).not.toBeNull();
    newNoteBtn.click();

    const titleInput = document.getElementById("note-title-input");
    const contentTextarea = document.getElementById("note-content-textarea");
    const saveBtn = document.getElementById("save-note-btn");

    titleInput.value = "测试标题";
    contentTextarea.value = "";
    saveBtn.click();

    expect(alert).toHaveBeenCalledWith("请输入内容");
  });
});