/* Studio state is deliberately client-only, bounded, and never evaluated as markup. */
(() => {
  const byId = (id) => document.getElementById(id);
  const message = (event, text) => {
    const region = event.target.closest('.detail-stage, .workbench')?.querySelector('[data-sample-status], #interaction-message');
    if (region) region.textContent = text;
  };
  document.addEventListener('click', (event) => {
    const opener = event.target.closest('[data-open-dialog]');
    if (opener) {
      const modal = byId(opener.dataset.openDialog);
      if (modal instanceof HTMLDialogElement) modal.showModal();
      else message(event, 'This browser does not support native modal dialogs.');
    }
    if (event.target.closest('[data-example-action]')) message(event, 'Sample action activated. Nothing was changed.');
  });
  document.addEventListener('submit', (event) => {
    if (!event.target.matches('[data-sample-form]')) return;
    event.preventDefault();
    message(event, 'Sample form passed native validation. No data was sent.');
  });
  const canvas = byId('preview-canvas');
  if (!canvas) return;
  const preview = byId('preview-content');
  const ids = { example:'control-example', variant:'control-variant', label:'control-label', length:'control-length', theme:'control-theme', scale:'control-scale', viewport:'control-viewport' };
  const controls = Object.fromEntries(Object.entries(ids).map(([key,id]) => [key,byId(id)]));
  const variantList = {
    button: [[ 'primary','Primary' ],[ 'secondary','Secondary' ],[ 'quiet','Quiet' ],[ 'warning','Warning' ],[ 'disabled','Disabled state' ]],
    field: [[ 'normal','Normal' ],[ 'error','Error state' ],[ 'disabled','Disabled state' ]],
    notice: [[ 'info','Information' ],[ 'success','Success' ],[ 'warning','Warning' ],[ 'danger','Danger' ]],
    tag: [[ 'neutral','Neutral' ],[ 'info','In review' ],[ 'success','Success' ],[ 'warning','Needs attention' ],[ 'danger','Danger' ]],
  };
  // Explicit values also make the official CSS subset scanner see these variant selectors.
  const buttonStyles = {primary:'ggds-button', secondary:'ggds-button ggds-button--secondary', quiet:'ggds-button ggds-button--quiet', warning:'ggds-button ggds-button--warning', disabled:'ggds-button'};
  const noticeStyles = {info:'ggds-notice', success:'ggds-notice ggds-notice--success', warning:'ggds-notice ggds-notice--warning', danger:'ggds-notice ggds-notice--danger'};
  const tagStyles = {neutral:'ggds-tag', info:'ggds-tag ggds-tag--info', success:'ggds-tag ggds-tag--success', warning:'ggds-tag ggds-tag--warning', danger:'ggds-tag ggds-tag--danger'};
  const defaults = {example:'button',variant:'primary',label:'Save changes',length:'normal',theme:'default',scale:'normal',viewport:'phone'};
  const baseLabels = {button:'Save changes',field:'Project name',notice:'An important update',tag:'Needs review'};
  const descriptions = {
    button:'Native button. Space and Enter activate an enabled button. Disabled buttons leave the Tab order.',
    field:'Native input with a visible label. Error state uses aria-invalid and has a specific described error message.',
    notice:'Notice with a text label and a readable explanation. A newly important dynamic message may need a live region.',
    tag:'Noninteractive status text. Its meaning remains available without the colour.',
    'component-dialog':'Named native modal dialog. Escape closes it; check focus moves into the dialog and returns on close.',
    'component-disclosure':'Native disclosure with pointer and keyboard access. Test its expanded state by using Space or Enter.',
    'component-table':'Name, caption, column headers and row headers. Keyboard focus can reach the scrollable table region.',
  };
  const storageKey = 'ggds-labs-visual-studio-v1';
  const canSelect = (select, value) => [...select.options].some(option => option.value === value);
  function el(tag, classes, text) {
    const item = document.createElement(tag);
    if (classes) item.className = classes;
    if (text !== undefined) item.textContent = text;
    return item;
  }
  function variants(value) {
    const options = variantList[controls.example.value] || [];
    byId('variants-wrap').hidden = !options.length;
    byId('text-wrap').hidden = !options.length;
    controls.variant.replaceChildren(...options.map(([key,label]) => new Option(label,key)));
    if (canSelect(controls.variant,value)) controls.variant.value = value;
  }
  function restore(config) {
    for (const key of ['example','length','theme','scale','viewport']) {
      controls[key].value = canSelect(controls[key],config[key]) ? config[key] : defaults[key];
    }
    controls.label.value = typeof config.label === 'string' ? config.label.slice(0,150) : defaults.label;
    variants(config.variant);
    render();
  }
  function luminance(colour) {
    const rgb = colour.match(/[\d.]+/g)?.map(Number);
    if (!rgb || rgb.length < 3) return null;
    const linear = rgb.slice(0,3).map((number) => {
      const x = number / 255;
      return x <= 0.04045 ? x/12.92 : ((x+.055)/1.055)**2.4;
    });
    return linear[0]*.2126 + linear[1]*.7152 + linear[2]*.0722;
  }
  function contrast(sample) {
    const report = byId('contrast');
    if (!sample || !sample.textContent.trim() || sample.disabled) {
      report.textContent = 'Rendered text contrast is not applicable to this entire sample.';
      return;
    }
    const foreground = getComputedStyle(sample).color;
    let node = sample, background;
    while (node instanceof HTMLElement) {
      const color = getComputedStyle(node).backgroundColor;
      if (color.startsWith('rgb(')) { background = color; break; }
      node = node.parentElement;
    }
    const a = luminance(foreground), b = luminance(background ?? '');
    if (a === null || b === null) {
      report.textContent = 'No solid RGB text/background pair was found. Check contrast manually.';
      return;
    }
    const ratio = (Math.max(a,b)+.05)/(Math.min(a,b)+.05);
    report.textContent = `Sample text contrast: ${ratio.toFixed(2)}:1. ${ratio >= 4.5 ? 'Meets the 4.5:1 normal-text threshold' : 'Below the 4.5:1 normal-text threshold'} for this pair only.`;
  }
  function render() {
    const example = controls.example.value, variant = controls.variant.value;
    const label = controls.label.value.trim().slice(0,150) || baseLabels[example] || 'GGDS reference';
    const text = controls.length.value === 'long' ? label + ' for this fictional community service request' : label;
    canvas.dataset.viewport = controls.viewport.value;
    canvas.dataset.accent = controls.theme.value;
    canvas.dataset.scale = controls.scale.value;
    const px = {phone:320,tablet:768,desktop:1024}[controls.viewport.value];
    byId('canvas-size').textContent = `${px} px target; rendered canvas ${Math.round(canvas.getBoundingClientRect().width)} px here.`;
    const template = byId(example);
    preview.replaceChildren();
    let sample;
    if (template instanceof HTMLTemplateElement) {
      preview.append(template.content.cloneNode(true));
      sample = preview.querySelector('h3, p, summary, caption, strong');
    } else if (example === 'button') {
      sample = el('button',buttonStyles[variant],text);
      sample.type = 'button';
      sample.disabled = variant === 'disabled';
      sample.setAttribute('data-example-action','');
      preview.append(sample);
    } else if (example === 'field') {
      const group = el('div','ggds-field');
      sample = el('label','ggds-label',text);
      sample.htmlFor = 'preview-field-input';
      const input = el('input','ggds-input');
      input.id = sample.htmlFor;
      input.disabled = variant === 'disabled';
      input.setAttribute('aria-describedby','preview-field-hint');
      const hint = el('p','ggds-hint','Use the public-facing name.');
      hint.id = 'preview-field-hint';
      group.append(sample,input,hint);
      if (variant === 'error') {
        const error = el('p','ggds-error-message','Error: enter a reference name.');
        error.id = 'preview-field-error';
        input.setAttribute('aria-invalid','true');
        input.setAttribute('aria-describedby',hint.id+' '+error.id);
        group.append(error);
      }
      preview.append(group);
    } else {
      sample = el(example === 'notice' ? 'div' : 'span',example === 'notice' ? noticeStyles[variant] : tagStyles[variant]);
      const name = controls.variant.selectedOptions[0]?.textContent || 'Status';
      if (example === 'notice') {
        sample.append(el('p','ggds-notice__title',name+': '+text),el('p','','This message uses the official feedback component.'));
      } else sample.textContent = name+': '+text;
      preview.append(sample);
    }
    byId('semantics').textContent = descriptions[example] || 'Inspect the rendered headings, names and roles with your browser’s accessibility tree.';
    byId('social-preview-title').textContent = variantList[example] ? text : controls.example.selectedOptions[0]?.textContent;
    const copy = preview.cloneNode(true);
    copy.querySelectorAll('[data-example-action]').forEach((n) => n.removeAttribute('data-example-action'));
    byId('code-output').textContent = copy.innerHTML.trim();
    contrast(sample);
  }
  controls.example.addEventListener('change',() => {
    controls.label.value = baseLabels[controls.example.value] || '';
    variants('');
    render();
  });
  for (const input of Object.values(controls).filter((input) => input !== controls.example)) {
    input.addEventListener(input === controls.label ? 'input' : 'change',render);
  }
  if ('ResizeObserver' in window) {
    new ResizeObserver((entries) => {
      const widths = {phone:320,tablet:768,desktop:1024};
      byId('canvas-size').textContent = `${widths[controls.viewport.value]} px target; rendered canvas ${Math.round(entries[0].target.getBoundingClientRect().width)} px here.`;
    }).observe(canvas);
  }
  const preference = matchMedia('(prefers-reduced-motion: reduce)');
  const setMotion = () => { byId('motion').textContent = 'System reduced motion: ' + (preference.matches ? 'on' : 'off') + '.'; };
  preference.addEventListener?.('change',setMotion);
  setMotion();
  byId('studio-save').addEventListener('click',() => {
    try {
      localStorage.setItem(storageKey,JSON.stringify(Object.fromEntries(Object.entries(controls).map(([key,field]) => [key,field.value]))));
      byId('save-message').textContent = 'Saved on this browser only. Nothing was published.';
    } catch { byId('save-message').textContent = 'Browser storage is unavailable. The preview is not saved.'; }
  });
  byId('studio-reset').addEventListener('click',() => {
    try { localStorage.removeItem(storageKey); } catch { /* reset the current screen anyway */ }
    restore(defaults);
    byId('save-message').textContent = 'Workspace reset.';
  });
  byId('copy-code').addEventListener('click',async () => {
    const code = byId('code-output');
    try {
      await navigator.clipboard.writeText(code.textContent);
      byId('copy-message').textContent = 'HTML copied.';
    } catch {
      const range = document.createRange();
      range.selectNodeContents(code);
      const selection = getSelection();
      selection.removeAllRanges();
      selection.addRange(range);
      byId('copy-message').textContent = 'HTML selected. Use your browser’s copy command.';
    }
  });
  let config = defaults;
  try {
    const raw = localStorage.getItem(storageKey);
    if (raw && raw.length < 1200) config = JSON.parse(raw) || defaults;
  } catch { /* private mode or malformed old config */ }
  restore(config);
})();
