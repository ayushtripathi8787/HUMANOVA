const shapes = {
  spark: 'M10 3c-.6 5.9-2.1 7.4-8 8 5.9.6 7.4 2.1 8 8 .6-5.9 2.1-7.4 8-8-5.9-.6-7.4-2.1-8-8ZM19 2v5m-2.5-2.5h5M19 16v5m-2.5-2.5h5',
  book:'M12 6Q7 3 2 5v14q5-2 10 1 5-3 10-1V5q-5-2-10 1v14',
  grid:'M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z',
  history:'M3 11a9 9 0 1 1 2 7M3 4v7h6m3-4v5l3 2',
  muted:'M11 4 6 9H3v6h3l5 5zM16 9l6 6m-6 0 6-6',
  sound:'M11 4 6 9H3v6h3l5 5zM15 8q4 4 0 8m3-11q7 7 0 14',
  settings:'M10 2h4l.6 2.6 2.3 1.3 2.6-.7 2 3.5-1.9 1.9v2.8l1.9 1.9-2 3.5-2.6-.7-2.3 1.3L14 22h-4l-.6-2.6-2.3-1.3-2.6.7-2-3.5 1.9-1.9v-2.8L2.5 8.7l2-3.5 2.6.7 2.3-1.3zM15.4 12a3.4 3.4 0 1 1-6.8 0 3.4 3.4 0 1 1 6.8 0',
  mic:'M9 5a3 3 0 1 1 6 0v7a3 3 0 1 1-6 0zM5 11v1a7 7 0 0 0 14 0v-1M12 19v3',
  wave:'M3 10v4M7.5 6v12M12 3v18M16.5 8v8M21 10v4',
  calendar:'M4 5h16q1 0 1 2v12q0 2-2 2H5q-2 0-2-2V7q0-2 1-2ZM7 3v4m10-4v4M3 10h18m-14 4h2m3 0h2m-7 3h2',
  timer:'M20 14a8 8 0 1 1-16 0 8 8 0 0 1 16 0M10 2h4m-2 0v4m5 2 2-2m-7 8 3-4',
  bulb:'M9 17c0-3-4-4-4-8a7 7 0 1 1 14 0c0 4-4 5-4 8zm1 3h4m-3 2h2',
  plus:'M12 5v14M5 12h14', close:'M6 6l12 12m0-12L6 18',
  send:'M3 3l18 9-18 9 3-9zm3 9h15',stop:'M6 6h12v12H6z',pause:'M8 5v14m8-14v14',play:'M7 4l12 8-12 8z',
  file:'M5 2h9l5 5v15H5zM14 2v6h5M9 12h6m-6 4h4',
  copy:'M9 8h12v13H9zM5 16H3V3h12v2',
  trash:'M3 6h18M9 6V3h6v3m-10 0 1 15h12l1-15M10 10v7m4-7v7',
  new:'M14 4H4v16h16v-9M10 14l.5-4L19 1.5 22 4.5 13.5 13z'
};
export function icon(name) {
  return '<svg aria-hidden="true" viewBox="0 0 24 24"><path d="'+shapes[name]+'"/></svg>';
}
document.querySelectorAll('[data-icon]').forEach(node=>node.innerHTML=icon(node.dataset.icon));
