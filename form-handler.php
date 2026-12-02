<?php
/**
 * Smile Center – appointment & contact form handler.
 * Works on any PHP host that can send mail (the live site's host runs PHP).
 * When the site is opened from disk (file://) the forms fall back to the visitor's email app instead.
 */
header('Content-Type: application/json');

$TO = 'info@smilecentermobile.com';

if ($_SERVER['REQUEST_METHOD'] !== 'POST') { http_response_code(405); echo json_encode(['ok' => false]); exit; }
if (!empty($_POST['website'])) { echo json_encode(['ok' => true]); exit; } // honeypot: silently drop bots

function clean($k, $max = 2000) {
    $v = isset($_POST[$k]) ? trim((string)$_POST[$k]) : '';
    $v = str_replace(["\r", "\0"], '', $v);
    return mb_substr($v, 0, $max);
}

$form    = clean('form', 20) === 'appointment' ? 'appointment' : 'contact';
$name    = clean('name', 120);
$phone   = clean('phone', 40);
$email   = clean('email', 160);
$message = clean('message', 4000);

$errors = [];
if ($name === '') $errors[] = 'name';
if (strlen(preg_replace('/\D/', '', $phone)) < 10) $errors[] = 'phone';
if (!filter_var($email, FILTER_VALIDATE_EMAIL)) $errors[] = 'email';
if ($message === '') $errors[] = 'message';
if ($errors) { http_response_code(422); echo json_encode(['ok' => false, 'errors' => $errors]); exit; }

$lines = [
    'Form: ' . ($form === 'appointment' ? 'Appointment Request' : 'Contact Message'),
    'Name: ' . $name,
    'Phone: ' . $phone,
    'Email: ' . $email,
];
if ($form === 'appointment') {
    $lines[] = 'Preferred Date: ' . clean('preferred_date', 20);
    $lines[] = 'Preferred Time: ' . clean('preferred_time', 20);
    $lines[] = 'SMS: ' . clean('sms', 60);
}
$lines[] = '';
$lines[] = 'Message:';
$lines[] = $message;

$subject = ($form === 'appointment' ? 'New Appointment Request – ' : 'New Website Message – ') . preg_replace('/[^\p{L}\p{N} .\'-]/u', '', $name);
$headers = [
    'From: Smile Center Website <no-reply@' . preg_replace('/^www\./', '', $_SERVER['HTTP_HOST'] ?? 'smilecentermobile.com') . '>',
    'Reply-To: ' . $email,
    'Content-Type: text/plain; charset=UTF-8',
];

$sent = @mail($TO, '=?UTF-8?B?' . base64_encode($subject) . '?=', implode("\n", $lines), implode("\r\n", $headers));
echo json_encode(['ok' => (bool)$sent]);
