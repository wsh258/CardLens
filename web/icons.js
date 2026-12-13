const paths={
 arrow:'M5 12h14m-6-6 6 6-6 6',
 up:'M6 18 18 6M7 6h11v11',
 down:'m6 9 6 6 6-6',
 moon:'M20.5 14A9 9 0 0 1 10 3a9 9 0 1 0 10.5 11Z',
 sun:'M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M5 19l1.5-1.5m11-11L19 5M17 12a5 5 0 1 1-10 0 5 5 0 1 1 10 0',
 globe:'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0ZM2 12h20M12 2c6 6 6 14 0 20C6 16 6 8 12 2Z',
 spark:'m10 3 2.4 6.6L19 12l-6.6 2.4L10 21l-2.4-6.6L1 12l6.6-2.4ZM19 2v6m-3-3h6',
 menu:'M4 7h16M4 12h16M4 17h16',close:'M5 5l14 14M5 19 19 5',
 filter:'M3 6h4m4 0h10M3 18h10m4 0h4M7 4h4v4H7zM13 16h4v4h-4z',
 check:'m4 12 5 5L20 6', back:'M19 12H5m6-6-6 6 6 6',
 card:'M5 5h14a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2ZM3 10h18M7 15h3',
 link:'M10 13a5 5 0 0 0 7 .5l3-3a5 5 0 0 0-7-7L11 5.5M14 11a5 5 0 0 0-7-.5l-3 3a5 5 0 0 0 7 7l2-2',
 search:'M17 10a7 7 0 1 1-14 0 7 7 0 0 1 14 0Zm-2 5 6 6',
 info:'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0ZM12 11v6m0-10v.3',
 plane:'M3 9l6 2 5-5q5-5 7-3t-3 7l-5 5 2 6-2 1-5-5-4 1 1-4-4-4Z',
 bag:'M4 7h16l1 14H3ZM8 10V6a4 4 0 0 1 8 0v4',
 game:'M8 6h8q4 0 5 6t-1 7q-2 1-5-3H9q-3 4-5 3t-1-7 5-6ZM6 11h4m-2-2v4m7-2h.5m2-2h.5',
 chart:'M3 3v18h18M8 16v-4m5 4V5m5 11V9',
 send:'m3 3 18 9-18 9 3-9Zm3 9h15',
 swap:'M3 8h17l-4-4M21 16H4l4 4',
}
export function ico(k,n=18){return '<svg class="icon" width="'+n+'" height="'+n+'" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round" fill="none" aria-hidden="true"><path d="'+paths[k]+'"/></svg>'}
const paint={jupiter:['#175144','#8edab3'],krak:['#5333ac','#c0a6ff'],bybit:['#1f232c','#ffb044'],cashi:['#065f4a','#7ce391'],pulsar:['#103ba9','#87bbff'],kast:['#1f3545','#d0e7ef'],ethena:['#243247','#87aadb'],infini:['#f8794d','#fbdef0'],solid:['#14374c','#75d3e4'],plasma:['#416492','#b0e6fc'],wirex:['#212a2c','#87fceb'],startale:['#642c86','#ddaaf3']}
export function plastic(id,large=false){
 const [bg,ink]=paint[id.split('-')[0]]||paint.kast
 const lines=Array.from({length:19},(_,i)=>'<ellipse cx="181" cy="103" rx="'+(43+i*4.5)+'" ry="'+(16+i*3.6)+'" transform="rotate('+(-48+i*.8)+' 181 103)"/>').join('')
 return '<svg class="plastic" viewBox="0 0 220 136" aria-hidden="true"><rect width="220" height="136" fill="'+bg+'"/><g fill="none" stroke="'+ink+'" opacity=".85" stroke-width="'+(large?.9:1.9)+'">'+lines+'</g><rect x="19" y="51" width="31" height="23" rx="5" fill="#efe1af"/><path d="M29 51v23m11 0V51M19 62h10m11 0h10" fill="none" stroke="#806d38"/><circle fill="white" opacity=".85" cx="183" cy="112" r="10"/><circle fill="'+ink+'" cx="195" cy="112" r="10"/><g fill="#fff">'+(large?'<text x="18" y="29" font-family="Arial,sans-serif" font-size="15" font-weight="bold">CardLens</text><text x="19" y="112" font-size="12" letter-spacing="2">••••  ••••</text>':'<path d="M18 18h49v8H18z"/>')+'</g></svg>'
}
