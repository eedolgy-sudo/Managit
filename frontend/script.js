const $ = id => document.getElementById(id);
const form = $('task-form'), nameInput = $('task-name'), description = $('task-description'), due = $('task-due');
const list = $('task-list'), message = $('message'), save = $('save'), cancel = $('cancel');
let editing = null, busy = false;
async function request(url, options = {}) {
  const response = await fetch(url, options);
  if (!response.ok) {
    const body = await response.json().catch(() => null);
    const detail = body?.detail;
    throw new Error(Array.isArray(detail) ? detail.map(x => x.msg).join('; ') : typeof detail === 'string' ? detail : `HTTP ${response.status}`);
  }
  return response.status === 204 ? null : response.json();
}
function parseDate(value) {
  if (!value) return null;
  // SQLite may return UTC timestamps without an explicit offset.
  const date = new Date(/(?:Z|[+-]\d{2}:\d{2})$/i.test(value) ? value : value + 'Z');
  return Number.isNaN(date.getTime()) ? null : date;
}
function displayDate(value) { return parseDate(value)?.toLocaleString() || 'Not set'; }
function localInput(value) {
  const d = parseDate(value); if (!d) return '';
  return new Date(d.getTime() - d.getTimezoneOffset()*60000).toISOString().slice(0,16);
}
function element(tag, text, cls) { const e = document.createElement(tag); e.textContent = text; if(cls) e.className = cls; return e; }
function resetForm() { editing = null; form.reset(); $('form-title').textContent = 'New task'; save.textContent = 'Add task'; cancel.hidden = true; }
function editTask(task) {
  if(busy) return;
  editing = task.id; nameInput.value = task.name; description.value = task.description || ''; due.value = localInput(task.due_date);
  $('form-title').textContent = 'Edit task'; save.textContent = 'Save changes'; cancel.hidden = false; nameInput.focus(); form.scrollIntoView({block:'nearest'});
}
async function loadTasks() {
  const tasks = await request('/tasks'); list.replaceChildren(); $('count').textContent = `${tasks.length} ${tasks.length === 1 ? 'task' : 'tasks'}`;
  if (!tasks.length) list.append(element('li','No tasks yet. Add your first task above.','empty'));
  for (const task of tasks) {
    const item = element('li','','task');
    item.append(element('h3',task.name));
    if(task.description) item.append(element('p',task.description,'description'));
    item.append(element('p',`Created: ${displayDate(task.date_created)}`,'meta'),element('p',`Due: ${displayDate(task.due_date)}`,'meta'));
    const actions = element('div','','actions');
    const edit = element('button','Edit','secondary'); edit.type='button'; edit.onclick=()=>editTask(task);
    const remove = element('button','Delete','danger'); remove.type='button';
    remove.onclick=async()=>{
      if(busy || !confirm(`Delete “${task.name}”?`)) return;
      busy=true; remove.disabled=true; save.disabled=true;
      try { await request(`/tasks/${task.id}`,{method:'DELETE'}); if(editing===task.id) resetForm(); await loadTasks(); message.textContent='Task deleted.'; }
      catch(e){message.textContent=`Could not delete or refresh tasks: ${e.message}`;}
      finally{busy=false;remove.disabled=false;save.disabled=false;}
    };
    actions.append(edit,remove); item.append(actions); list.append(item);
  }
}
cancel.onclick=()=>{if(!busy)resetForm();};
form.onsubmit=async event=>{
  event.preventDefault(); if(busy)return;
  const name=nameInput.value.trim(); if(!name){message.textContent='Enter a task name.';return;}
  const isEdit=editing!==null;
  const data={name,description:description.value.trim(),due_date:due.value?new Date(due.value).toISOString():null};
  busy=true;save.disabled=true;cancel.disabled=true;
  try{await request(isEdit?`/tasks/${editing}`:'/tasks',{method:isEdit?'PATCH':'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});resetForm();await loadTasks();message.textContent=isEdit?'Task updated.':'Task added.';}
  catch(e){message.textContent=`Could not save or refresh tasks: ${e.message}`;}
  finally{busy=false;save.disabled=false;cancel.disabled=false;}
};
loadTasks().catch(e=>{message.textContent=`Could not load tasks: ${e.message}`;});
