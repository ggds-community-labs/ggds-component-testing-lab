/* Original interactive design prototype: vanilla JS, no backend and no stored personal data. */
(() => {
  'use strict';
  const $ = (s, node = document) => node.querySelector(s);
  const $$ = (s, node = document) => [...node.querySelectorAll(s)];
  const frame = $('#canvas-frame');
  const stateSelect = $('#setting-state');
  const copySelect = $('#setting-copy');
  const densitySelect = $('#setting-density');
  const field = $('#spec-field');
  const hint = $('#field-hint');
  const stateCaption = $('#state-caption');
  const demoStatus = $('#demo-action-status');
  const inspectorStatus = $('#inspector-status');
  const dialog = $('#sample-modal');
  const headline = $('.type-xxl');
  const bodyCopy = $('.type-p');
  const familyNames = {all:'Overview',colour:'Colour system',typography:'Typography',actions:'Actions & states',feedback:'Messages',data:'Data display'};
  let family = 'all';

  const setStatus = (message) => { inspectorStatus.textContent = message; };
  const updateFamily = (next) => {
    family = familyNames[next] ? next : 'all';
    $$('.side-link').forEach(button => {
      const active = button.dataset.family === family;
      button.classList.toggle('active', active);
      button.setAttribute('aria-pressed', String(active));
    });
    $('#family-name').textContent = familyNames[family];
    $('#inspector-family').textContent = family === 'all' ? 'All specimens' : familyNames[family];
    $$('.spec-panel').forEach(panel => {
      const show = family === 'all' || panel.dataset.section === family || (family === 'actions' && panel.dataset.section === 'pattern');
      panel.hidden = !show;
    });
    frame.classList.toggle('focused-specimen', family !== 'all');
    setStatus(family === 'all' ? 'Full specimen board restored.' : 'Showing the ' + familyNames[family].toLowerCase() + ' specimens.');
  };
  $$('.side-link').forEach(button => button.addEventListener('click', () => updateFamily(button.dataset.family)));

  const setDevice = (width) => {
    const name = ['desktop','tablet','phone'].includes(width) ? width : 'desktop';
    frame.classList.remove('device-desktop','device-tablet','device-phone');
    if (name !== 'desktop') frame.classList.add('device-' + name);
    $$('.device').forEach(button => {
      const active = button.dataset.width === name;
      button.classList.toggle('active', active);
      button.setAttribute('aria-pressed', String(active));
    });
    $('#inspector-size').textContent = name === 'desktop' ? 'Responsive' : name === 'tablet' ? '610px target' : '390px target';
    setStatus('Canvas set to ' + name + '. Narrow browser widths limit actual rendered size.');
  };
  $$('.device').forEach(button => button.addEventListener('click', () => setDevice(button.dataset.width)));

  const applyState = () => {
    const state = stateSelect.value;
    const disabled = state === 'disabled';
    const invalid = state === 'error';
    const focus = state === 'focus';
    $('#spec-primary').disabled = disabled;
    $('#spec-secondary').disabled = disabled;
    $('#spec-tertiary').disabled = disabled;
    field.disabled = disabled;
    field.classList.toggle('invalid', invalid);
    field.setAttribute('aria-invalid', String(invalid));
    field.setAttribute('aria-describedby', 'field-hint');
    hint.classList.toggle('error-text', invalid);
    hint.textContent = invalid ? 'Error: enter the complete service reference.' : disabled ? 'This field is unavailable in the disabled state.' : state === 'success' ? 'Reference validated for this fictional example.' : 'Reference number from your confirmation.';
    frame.classList.toggle('focus-demo', focus);
    stateCaption.textContent = state.toUpperCase() + ' STATE';
    demoStatus.textContent = state === 'success' ? 'Sample state changed: ready to continue.' : invalid ? 'There is a problem with the reference. This is a demonstration only.' : focus ? 'Focus example: check the gold outline around the field.' : disabled ? 'Actions disabled for this example.' : 'Choose a state in the inspector to stress-test this form.';
    if (state === 'success') demoStatus.style.color = '#0d6b3a';
    else if (invalid) demoStatus.style.color = '#b3261e';
    else demoStatus.style.color = '#526c62';
    setStatus('Applied the ' + state + ' state. The canvas has changed.');
  };
  stateSelect.addEventListener('change', applyState);
  const applyCopy = () => {
    const isLong = copySelect.value === 'long';
    headline.textContent = isLong ? 'Built for every person across every community.' : 'Built for everyone.';
    bodyCopy.textContent = isLong ?
      'Clear, practical and accessible language helps people in different communities find what they need, understand the requirements, and complete important tasks without expensive devices, unlimited data or specialist knowledge.' :
      'Clear, practical language helps people find what they need and complete important tasks with confidence.';
    frame.classList.toggle('state-long', isLong);
    setStatus(isLong ? 'Long-content stress test enabled. Check text wrapping and reflow.' : 'Standard content length restored.');
  };
  copySelect.addEventListener('change', applyCopy);
  const applyDensity = () => {
    frame.classList.toggle('state-compact', densitySelect.value === 'compact');
    setStatus(densitySelect.value === 'compact' ? 'Compact density applied.' : 'Comfortable density restored.');
  };
  densitySelect.addEventListener('change', applyDensity);

  ['spec-primary','spec-secondary','spec-tertiary'].forEach(id => $('#' + id).addEventListener('click',() => {
    demoStatus.textContent = id === 'spec-primary' ? 'Example action completed. No data was submitted.' : id === 'spec-secondary' ? 'You selected the secondary action.' : 'Example step skipped. Nothing was stored.';
  }));
  $('#open-dialog').addEventListener('click',() => {
    if (typeof dialog.showModal === 'function') dialog.showModal();
    else setStatus('Your browser cannot open a native modal dialog.');
  });
  dialog?.addEventListener('close',() => setStatus('Confirmation example closed. Nothing was changed.'));
  $('#reset-all').addEventListener('click', () => {
    stateSelect.value='default';
    copySelect.value='normal';
    densitySelect.value='comfortable';
    field.value='';
    applyState();
    applyCopy();
    applyDensity();
    updateFamily('all');
    setDevice('desktop');
    setStatus('Studio reset to the original specimen board.');
  });
  $('#copy-specimen').addEventListener('click', async () => {
    const markup = (family === 'all' ? $('.canvas-grid') : $('.spec-panel[data-section="' + family + '"]'))?.outerHTML || $('.canvas-grid').outerHTML;
    try {
      await navigator.clipboard.writeText(markup);
      setStatus('Example markup copied. This is a proposed application composition; verify actual GGDS component APIs before production use.');
    } catch (error) {
      setStatus('Copy permission unavailable. Inspect the HTML from the public GitHub source instead.');
    }
  });
  applyState();
  applyCopy();
  applyDensity();
  updateFamily('all');
  setDevice('desktop');
  setStatus('Try a component family, state or viewport. All figures are synthetic.');
})();