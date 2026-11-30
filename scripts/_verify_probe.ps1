$ErrorActionPreference = 'SilentlyContinue'
$url = 'https://martinfowler.com/eaaDev/EventSourcing.html'
$out = 'D:\文档\编程\loxharness\scripts\_verify_probe_result.txt'
$lines = @()
$lines += "=== proxy probe $(Get-Date -Format o) ==="
foreach ($px in @('http://127.0.0.1:10808','socks5://127.0.0.1:10808')) {
  $code = & curl.exe -x $px --max-time 20 -L -s -o NUL -w "%{http_code}" $url 2>&1
  $lines += "$px => http_code=$code"
}
$code = & curl.exe --max-time 20 -L -s -o NUL -w "%{http_code}" $url 2>&1
$lines += "direct(no proxy) => http_code=$code"
$lines | Out-File -FilePath $out -Encoding utf8
