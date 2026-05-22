/* Waves Method Book Toolkit - UI behaviour.
   Wires every sheet's buttons to the Flask endpoints in server.py. */

(() => {
  "use strict";

  // ---------- State ----------
  const state = {
    project: "",
    interview: [],     // [{role, content}]
    draftOutput: "",
    reviewFiles: [],   // file names in 00-planning/Review Checklists
  };

  // ---------- DOM helpers ----------
  const $ = (id) => document.getElementById(id);
  const on = (id, ev, fn) => { const el = $(id); if (el) el.addEventListener(ev, fn); };

  function setStatus(msg) {
    const s1 = $("ribbon-status");
    const s2 = $("status-last");
    const fx = $("formula-input");
    if (s1) s1.textContent = msg;
    if (s2) s2.textContent = msg;
    if (fx) fx.value = msg;
  }

  function setProjectStatus() {
    $("status-project").textContent = state.project ? `Project: ${state.project}` : "No project";
  }

  function setNameBox(val) {
    const n = $("name-box");
    if (n) n.value = val;
  }

  function appendOutput(id, text) {
    const el = $(id);
    if (!el) return;
    el.textContent = (el.textContent + "\n" + text).trim();
    el.scrollTop = el.scrollHeight;
  }

  function setOutput(id, text) {
    const el = $(id);
    if (!el) return;
    el.textContent = text || "";
    el.scrollTop = 0;
  }

  // ---------- API ----------
  async function api(path, opts = {}) {
    const init = { method: opts.method || "GET", headers: {} };
    if (opts.body !== undefined) {
      init.headers["Content-Type"] = "application/json";
      init.body = JSON.stringify(opts.body);
    }
    const resp = await fetch(path, init);
    let data;
    try { data = await resp.json(); }
    catch (e) { data = { error: `Invalid JSON (${resp.status})` }; }
    if (!resp.ok) {
      const msg = data && data.error ? data.error : `HTTP ${resp.status}`;
      throw new Error(msg);
    }
    return data;
  }

  function requireProject() {
    if (!state.project) { setStatus("Select or create a project first."); return false; }
    return true;
  }

  // ---------- Tabs ----------
  function switchTab(name) {
    document.querySelectorAll(".sheet").forEach(s => s.classList.remove("active"));
    document.querySelectorAll(".tab").forEach(t => t.classList.remove("active"));
    const sheet = document.querySelector(`.sheet[data-sheet="${name}"]`);
    const tab = document.querySelector(`.tab[data-tab="${name}"]`);
    if (sheet) sheet.classList.add("active");
    if (tab) tab.classList.add("active");
    setNameBox(name.charAt(0).toUpperCase() + name.slice(1));
  }

  document.querySelectorAll(".sheet-tabs .tab").forEach(t => {
    t.addEventListener("click", () => switchTab(t.dataset.tab));
  });

  // ---------- Projects ----------
  async function loadProjects() {
    try {
      const data = await api("/api/projects");
      const sel = $("project-select");
      const current = state.project;
      sel.innerHTML = '<option value="">(none)</option>';
      data.projects.forEach(p => {
        const o = document.createElement("option");
        o.value = p.name;
        o.textContent = p.name;
        sel.appendChild(o);
      });
      if (current && data.projects.some(p => p.name === current)) {
        sel.value = current;
      } else if (data.projects.length > 0 && !state.project) {
        sel.value = data.projects[0].name;
        state.project = data.projects[0].name;
      }
      setProjectStatus();
      setStatus(`Loaded ${data.projects.length} project(s).`);
    } catch (e) {
      setStatus("Could not load projects: " + e.message);
    }
  }

  on("refresh-projects", "click", loadProjects);

  on("project-select", "change", (ev) => {
    state.project = ev.target.value || "";
    setProjectStatus();
    setStatus(state.project ? `Active project: ${state.project}` : "No project selected.");
  });

  // ---------- Setup ----------
  on("btn-init", "click", async () => {
    const name = $("setup-name").value.trim();
    const genre = $("setup-genre").value;
    if (!name) { setOutput("setup-output", "Project name is required."); return; }
    setStatus("Initialising project...");
    try {
      const r = await api("/api/project/init", { method: "POST", body: { name, genre } });
      setOutput("setup-output", (r.stdout || "") + (r.stderr ? "\n" + r.stderr : ""));
      state.project = name;
      await loadProjects();
      $("project-select").value = name;
      setProjectStatus();
      setStatus(`Project "${name}" initialised.`);
    } catch (e) {
      setOutput("setup-output", "Error: " + e.message);
      setStatus("Init failed.");
    }
  });

  // ---------- Interview ----------
  function renderChat(containerId, messages) {
    const el = $(containerId);
    el.innerHTML = "";
    messages.forEach(m => {
      const div = document.createElement("div");
      div.className = "msg " + (m.role === "user" ? "user" : "assistant");
      const who = document.createElement("div");
      who.className = "who";
      who.textContent = m.role === "user" ? "You" : "Claude";
      const body = document.createElement("div");
      body.textContent = m.content;
      div.appendChild(who);
      div.appendChild(body);
      el.appendChild(div);
    });
    el.scrollTop = el.scrollHeight;
  }

  function interviewSystemPrompt(mode) {
    const base = "You are conducting a clarifying interview with a book author using the Waves Method. ";
    switch (mode) {
      case "audience":
        return base + "Focus only on the target audience: who they are, their pains, what they've already tried, what transformation they want. Ask one question at a time.";
      case "thesis":
        return base + "Pressure-test the author's thesis. Ask sharp questions about what is genuinely new, what evidence supports it, what a critic would say. One question at a time.";
      case "stories":
        return base + "Elicit concrete stories the author can use. For each story ask: what happened, who was there, what changed, what the reader learns. One story at a time.";
      default:
        return base + "Cover thesis, audience, voice, and key stories. Ask one or at most two tightly scoped questions per turn. Be warm but probing.";
    }
  }

  on("btn-interview-start", "click", async () => {
    if (state.interview.length === 0) {
      const mode = $("interview-mode").value;
      state.interview.push({
        role: "user",
        content: `Start a ${mode} interview. Ask the first question.`,
      });
    }
    await sendInterview();
  });

  on("btn-interview-send", "click", async () => {
    const text = $("interview-message").value.trim();
    if (!text) return;
    state.interview.push({ role: "user", content: text });
    $("interview-message").value = "";
    renderChat("interview-chat", state.interview);
    await sendInterview();
  });

  async function sendInterview() {
    const mode = $("interview-mode").value;
    setStatus("Asking Claude...");
    renderChat("interview-chat", state.interview);
    try {
      const r = await api("/api/llm/chat", {
        method: "POST",
        body: {
          extend_system: interviewSystemPrompt(mode),
          messages: state.interview,
          max_tokens: 1200,
        },
      });
      state.interview.push({ role: "assistant", content: r.content || "(no content)" });
      renderChat("interview-chat", state.interview);
      setStatus("Interview turn complete.");
    } catch (e) {
      setStatus("Interview error: " + e.message);
    }
  }

  on("btn-interview-reset", "click", () => {
    state.interview = [];
    renderChat("interview-chat", state.interview);
    setStatus("Interview reset.");
  });

  on("btn-interview-save", "click", async () => {
    if (!requireProject()) return;
    const lines = ["# Author Interview", ""];
    state.interview.forEach(m => {
      lines.push(`## ${m.role === "user" ? "Author" : "Claude"}`, "", m.content, "");
    });
    try {
      await api("/api/project/file", {
        method: "POST",
        body: {
          project: state.project,
          rel: "00-planning/author-interview.md",
          content: lines.join("\n"),
        },
      });
      setStatus("Saved to 00-planning/author-interview.md");
    } catch (e) {
      setStatus("Save failed: " + e.message);
    }
  });

  // ---------- Planning files ----------
  on("btn-plan-load", "click", async () => {
    if (!requireProject()) return;
    const rel = $("plan-file").value;
    try {
      const r = await api(`/api/project/file?project=${encodeURIComponent(state.project)}&rel=${encodeURIComponent(rel)}`);
      $("plan-editor").value = r.content || "";
      setStatus(`Loaded ${rel}`);
    } catch (e) {
      setStatus("Load failed: " + e.message);
    }
  });

  on("btn-plan-save", "click", async () => {
    if (!requireProject()) return;
    const rel = $("plan-file").value;
    const content = $("plan-editor").value;
    try {
      await api("/api/project/file", {
        method: "POST",
        body: { project: state.project, rel, content },
      });
      setStatus(`Saved ${rel}`);
    } catch (e) {
      setStatus("Save failed: " + e.message);
    }
  });

  on("btn-plan-ai-draft", "click", async () => {
    if (!requireProject()) return;
    const rel = $("plan-file").value;
    const existing = $("plan-editor").value;
    const prompt =
      `Draft or improve the file "${rel}" for the book project "${state.project}". ` +
      `It must follow the Waves Method conventions used in this toolkit. ` +
      `Return Markdown only, no preamble. ` +
      `Current content (may be empty):\n\n${existing || "(empty)"}\n`;
    setStatus("Drafting with Claude...");
    try {
      const r = await api("/api/llm/chat", {
        method: "POST",
        body: {
          messages: [{ role: "user", content: prompt }],
          max_tokens: 4096,
        },
      });
      $("plan-editor").value = r.content || "";
      setStatus("Draft ready. Review and Save.");
    } catch (e) {
      setStatus("Draft failed: " + e.message);
    }
  });

  // ---------- Tasks ----------
  on("btn-tasks-create", "click", async () => {
    if (!requireProject()) return;
    setStatus("Creating Tasks.xlsx...");
    try {
      const r = await api("/api/tasklist/create", { method: "POST", body: { project: state.project } });
      setOutput("tasks-output", (r.stdout || "") + (r.stderr ? "\n" + r.stderr : ""));
      await loadTasks();
      setStatus("Tasks file ready.");
    } catch (e) { setStatus("Create failed: " + e.message); }
  });

  on("btn-tasks-reload", "click", () => { if (requireProject()) loadTasks(); });

  on("btn-tasks-summary", "click", async () => {
    if (!requireProject()) return;
    try {
      const r = await api(`/api/tasklist/summary?project=${encodeURIComponent(state.project)}`);
      setOutput("tasks-output", (r.stdout || "") + (r.stderr ? "\n" + r.stderr : ""));
    } catch (e) { setStatus("Summary failed: " + e.message); }
  });

  async function loadTasks() {
    try {
      const r = await api(`/api/tasklist/list?project=${encodeURIComponent(state.project)}`);
      renderTasks(r.rows || []);
      setStatus(`Loaded ${r.rows.length} tasks.`);
    } catch (e) {
      setStatus("Load tasks: " + e.message);
      renderTasks([]);
    }
  }

  function renderTasks(rows) {
    const tbody = document.querySelector("#task-table tbody");
    tbody.innerHTML = "";
    const statuses = ["", "todo", "in-progress", "done", "blocked"];
    rows.forEach(r => {
      const tr = document.createElement("tr");
      const add = (val) => {
        const td = document.createElement("td");
        td.textContent = val == null ? "" : String(val);
        tr.appendChild(td);
      };
      add(r.num);
      add(r.phase);
      add(r.wave);
      add(r.task);
      add(r.details);

      const tdStatus = document.createElement("td");
      const sel = document.createElement("select");
      statuses.forEach(s => {
        const o = document.createElement("option");
        o.value = s; o.textContent = s || "(none)";
        if ((r.status || "") === s) o.selected = true;
        sel.appendChild(o);
      });
      sel.addEventListener("change", () => updateTaskCell(r.num, { status: sel.value }));
      tdStatus.appendChild(sel);
      tr.appendChild(tdStatus);

      const tdDate = document.createElement("td");
      tdDate.textContent = r.date || "";
      tr.appendChild(tdDate);

      const tdNotes = document.createElement("td");
      const inp = document.createElement("input");
      inp.type = "text";
      inp.value = r.notes || "";
      inp.addEventListener("change", () => updateTaskCell(r.num, { notes: inp.value }));
      tdNotes.appendChild(inp);
      tr.appendChild(tdNotes);

      tbody.appendChild(tr);
    });
  }

  async function updateTaskCell(num, patch) {
    try {
      const body = { project: state.project, task: num, ...patch };
      const r = await api("/api/tasklist/update", { method: "POST", body });
      setOutput("tasks-output", (r.stdout || "") + (r.stderr ? "\n" + r.stderr : ""));
      setStatus(`Task ${num} updated.`);
    } catch (e) { setStatus("Update failed: " + e.message); }
  }

  // ---------- Draft ----------
  on("btn-draft-run", "click", async () => {
    if (!requireProject()) return;
    const title = $("draft-title").value.trim();
    const words = parseInt($("draft-wordcount").value, 10) || 3000;
    const hook  = $("draft-hook").value.trim();
    const arg   = $("draft-argument").value.trim();
    const sto   = $("draft-stories").value.trim();
    const take  = $("draft-takeaway").value.trim();
    const close = $("draft-close").value.trim();
    const extra = $("draft-context").value.trim();

    if (!title) { setStatus("Chapter number + title required."); return; }

    // Pull planning context to ground the draft.
    let planning = "";
    try {
      const files = ["thesis.md", "audience.md", "style-guide.md", "outline.md", "chapter-structures.md"];
      for (const f of files) {
        try {
          const r = await api(`/api/project/file?project=${encodeURIComponent(state.project)}&rel=${encodeURIComponent("00-planning/" + f)}`);
          planning += `\n\n### ${f}\n${r.content}`;
        } catch { /* missing files are fine */ }
      }
    } catch { /* ignore */ }

    const prompt = [
      `Draft chapter "${title}" for project "${state.project}".`,
      `Target ~${words} words of finished manuscript prose. Markdown only, no preamble.`,
      `Open with the hook, deliver the argument through story first, then name the lesson, end on the closing beat.`,
      ``,
      `Hook: ${hook || "(not provided)"}`,
      `Core argument: ${arg || "(not provided)"}`,
      `Key stories / examples: ${sto || "(not provided)"}`,
      `One-sentence takeaway: ${take || "(not provided)"}`,
      `Closing beat: ${close || "(not provided)"}`,
      extra ? `Additional context: ${extra}` : "",
      planning ? `\nProject planning documents:\n${planning}` : "",
    ].filter(Boolean).join("\n");

    setStatus("Drafting chapter with Claude...");
    try {
      const r = await api("/api/llm/chat", {
        method: "POST",
        body: {
          messages: [{ role: "user", content: prompt }],
          max_tokens: 8192,
        },
      });
      state.draftOutput = r.content || "";
      $("draft-output").value = state.draftOutput;
      setStatus(`Draft ready (${(r.usage && r.usage.output_tokens) || "?"} output tokens).`);
    } catch (e) { setStatus("Draft failed: " + e.message); }
  });

  on("btn-draft-save", "click", async () => {
    if (!requireProject()) return;
    const fname = $("draft-filename").value.trim() || "chapter.md";
    const content = $("draft-output").value;
    if (!content) { setStatus("Nothing to save."); return; }
    try {
      await api("/api/project/file", {
        method: "POST",
        body: { project: state.project, rel: `01-manuscript/${fname}`, content },
      });
      setStatus(`Saved 01-manuscript/${fname}`);
    } catch (e) { setStatus("Save failed: " + e.message); }
  });

  // ---------- Scan ----------
  on("btn-scan-run", "click", async () => {
    if (!requireProject()) return;
    setStatus("Running style scan...");
    try {
      const r = await api("/api/scan", { method: "POST", body: { project: state.project } });
      if (r.stderr) setOutput("scan-output", r.stderr);
      const tbody = document.querySelector("#scan-table tbody");
      tbody.innerHTML = "";
      const data = r.data;
      if (data && Array.isArray(data.chapters)) {
        data.chapters.forEach(c => {
          const tr = document.createElement("tr");
          const bandedWords = (c.banned_words_hits || []).map(h => `${h.word}(${h.count})`).join(", ");
          const bandedPhr   = (c.banned_phrases_hits || []).map(h => `${h.phrase}(${h.count})`).join(", ");
          [
            c.file, c.word_count, c.sentence_count, c.std_sentence_length,
            c.fragment_count, c.and_but_so_starts, c.single_sentence_paragraphs,
            c.em_dashes, c.semicolons, bandedWords, bandedPhr,
          ].forEach(val => {
            const td = document.createElement("td");
            td.textContent = val == null ? "" : String(val);
            tr.appendChild(td);
          });
          tbody.appendChild(tr);
        });
        setStatus(`Scan complete. ${data.chapters.length} chapter(s).`);
      } else {
        setStatus("Scan ran but returned no data.");
      }
    } catch (e) { setStatus("Scan failed: " + e.message); }
  });

  // ---------- Reviews ----------
  on("btn-reviews-generate", "click", async () => {
    if (!requireProject()) return;
    setStatus("Generating 19 review checklists...");
    try {
      const r = await api("/api/review/generate", { method: "POST", body: { project: state.project } });
      setOutput("reviews-output", (r.stdout || "") + (r.stderr ? "\n" + r.stderr : ""));
      await loadReviewFiles();
      setStatus("Review checklists generated.");
    } catch (e) { setStatus("Generate failed: " + e.message); }
  });

  async function loadReviewFiles() {
    try {
      const r = await api(`/api/project/files?project=${encodeURIComponent(state.project)}`);
      state.reviewFiles = (r.reviews || []).map(f => f.name);
      renderReviewTable();
    } catch { state.reviewFiles = []; renderReviewTable(); }
  }

  function renderReviewTable() {
    const tbody = document.querySelector("#review-table tbody");
    tbody.innerHTML = "";
    state.reviewFiles.forEach((name, idx) => {
      const tr = document.createElement("tr");
      const add = (txt) => {
        const td = document.createElement("td");
        td.textContent = txt;
        tr.appendChild(td);
        return td;
      };
      add(String(idx + 1));
      add(name);
      const tdStatus = add("pending");
      tdStatus.innerHTML = '<span class="pill">pending</span>';
      const tdFindings = document.createElement("td");
      tdFindings.textContent = "";
      tr.appendChild(tdFindings);

      const tdAct = document.createElement("td");
      const btn = document.createElement("button");
      btn.className = "btn";
      btn.textContent = "Run";
      btn.addEventListener("click", () => runOneReview(idx));
      tdAct.appendChild(btn);
      tr.appendChild(tdAct);

      tbody.appendChild(tr);
    });
  }

  async function runOneReview(idx) {
    const name = state.reviewFiles[idx];
    if (!name) return;
    const row = document.querySelector(`#review-table tbody tr:nth-child(${idx + 1})`);
    const tdStatus   = row.children[2];
    const tdFindings = row.children[3];
    tdStatus.innerHTML = '<span class="pill run">running</span>';

    try {
      const rel = "00-planning/Review Checklists/" + name;
      const check = await api(`/api/project/file?project=${encodeURIComponent(state.project)}&rel=${encodeURIComponent(rel)}`);

      // Gather manuscript as one bundle.
      const files = await api(`/api/project/files?project=${encodeURIComponent(state.project)}`);
      const chapters = files.manuscript || [];
      let manuscript = "";
      for (const f of chapters) {
        try {
          const c = await api(`/api/project/file?project=${encodeURIComponent(state.project)}&rel=${encodeURIComponent(f.rel)}`);
          manuscript += `\n\n### ${f.name}\n${c.content}`;
        } catch { /* skip */ }
      }

      const prompt =
        `You are executing the following review checklist against the manuscript. ` +
        `Return your findings in the exact OUTPUT FORMAT specified in the checklist. ` +
        `At the end, include a FINAL SUMMARY with counts per severity.\n\n` +
        `=== CHECKLIST ===\n${check.content}\n\n` +
        `=== MANUSCRIPT ===${manuscript}\n`;

      const r = await api("/api/llm/chat", {
        method: "POST",
        body: {
          messages: [{ role: "user", content: prompt }],
          max_tokens: 4096,
        },
      });

      const text = r.content || "";
      tdFindings.textContent = text.slice(0, 400) + (text.length > 400 ? "..." : "");
      tdStatus.innerHTML = '<span class="pill ok">done</span>';
      appendOutput("reviews-output", `--- ${name} ---\n${text}\n`);
    } catch (e) {
      tdStatus.innerHTML = '<span class="pill fail">error</span>';
      tdFindings.textContent = e.message;
    }
  }

  on("btn-reviews-run-all", "click", async () => {
    if (!requireProject()) return;
    if (state.reviewFiles.length === 0) await loadReviewFiles();
    for (let i = 0; i < state.reviewFiles.length; i++) {
      setStatus(`Review ${i + 1} of ${state.reviewFiles.length}`);
      // eslint-disable-next-line no-await-in-loop
      await runOneReview(i);
    }
    setStatus("All reviews complete.");
  });

  // ---------- Render ----------
  on("btn-render-preview", "click", async () => {
    if (!requireProject()) return;
    const author    = $("render-author").value.trim();
    const chapters  = parseInt($("render-preview-n").value, 10) || 3;
    setStatus("Rendering preview PDF...");
    try {
      const r = await api("/api/render/preview", {
        method: "POST",
        body: { project: state.project, author, chapters },
      });
      setOutput("render-output", (r.stdout || "") + (r.stderr ? "\n" + r.stderr : ""));
      const a = $("btn-render-download-preview");
      a.style.display = "inline-block";
      a.href = `/api/download?project=${encodeURIComponent(state.project)}&rel=${encodeURIComponent(state.project + "_Preview.pdf")}`;
      setStatus("Preview PDF ready.");
    } catch (e) { setStatus("Preview failed: " + e.message); }
  });

  on("btn-render-full", "click", async () => {
    if (!requireProject()) return;
    const author   = $("render-author").value.trim();
    const subtitle = $("render-subtitle").value.trim();
    setStatus("Rendering full PDF...");
    try {
      const r = await api("/api/render/full", {
        method: "POST",
        body: { project: state.project, author, subtitle },
      });
      setOutput("render-output", (r.stdout || "") + (r.stderr ? "\n" + r.stderr : ""));
      const a = $("btn-render-download-full");
      a.style.display = "inline-block";
      a.href = `/api/download?project=${encodeURIComponent(state.project)}&rel=${encodeURIComponent(state.project + "_Final.pdf")}`;
      setStatus("Full PDF ready.");
    } catch (e) { setStatus("Full render failed: " + e.message); }
  });

  // ---------- QA ----------
  on("btn-qa-run", "click", async () => {
    if (!requireProject()) return;
    const kind = $("qa-kind").value;
    setStatus("Running final QA...");
    try {
      const r = await api("/api/qa", { method: "POST", body: { project: state.project, kind } });
      const sum = $("qa-summary");
      const tbody = document.querySelector("#qa-table tbody");
      tbody.innerHTML = "";
      const d = r.data;
      if (d) {
        const parts = [];
        parts.push(`<span class="tag">${(d.total_pages || 0)} pages</span>`);
        parts.push(`<span class="tag ${d.widows_count ? "fail" : "pass"}">Widows: ${d.widows_count || 0}</span>`);
        parts.push(`<span class="tag ${d.orphans_count ? "fail" : "pass"}">Orphans: ${d.orphans_count || 0}</span>`);
        parts.push(`<span class="tag ${d.loose_spacing_count ? "fail" : "pass"}">Loose spacing: ${d.loose_spacing_count || 0}</span>`);
        sum.innerHTML = parts.join(" ");

        const pushRows = (kind, arr) => {
          (arr || []).forEach(it => {
            const tr = document.createElement("tr");
            [kind, it.page, it.detail || JSON.stringify(it)].forEach(v => {
              const td = document.createElement("td"); td.textContent = v == null ? "" : String(v); tr.appendChild(td);
            });
            tbody.appendChild(tr);
          });
        };
        pushRows("widow", d.widows);
        pushRows("orphan", d.orphans);
        pushRows("spacing", d.loose_spacing);

        setStatus("QA complete.");
      } else {
        sum.textContent = (r.stderr || "No data.");
        setStatus("QA finished with no parsed data.");
      }
    } catch (e) { setStatus("QA failed: " + e.message); }
  });

  // ---------- Settings ----------
  async function loadSettings() {
    try {
      const r = await api("/api/settings");
      $("set-model").value = r.model || "";
      $("set-status").value = r.api_key_set
        ? `Key loaded from ${r.api_key_source}`
        : "No key set";
      $("set-projects-dir").value = r.projects_dir || "";
      $("status-llm").textContent = "LLM: " + (r.api_key_set ? (r.model || "configured") : "no key");
    } catch (e) {
      setStatus("Settings load failed: " + e.message);
    }
  }

  on("btn-settings-save", "click", async () => {
    const body = {
      model: $("set-model").value.trim(),
    };
    const keyVal = $("set-key").value;
    if (keyVal) body.api_key = keyVal;
    try {
      await api("/api/settings", { method: "POST", body });
      $("set-key").value = "";
      await loadSettings();
      setStatus("Settings saved.");
    } catch (e) { setStatus("Settings save failed: " + e.message); }
  });

  // ---------- Boot ----------
  (async function init() {
    setStatus("Ready.");
    await loadSettings();
    await loadProjects();
  })();
})();
