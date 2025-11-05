<?php

set_time_limit(0);
require("classes/class.db.php");
require("classes/class.files.php");
require("classes/class.geo.php");
$config = require('config/config.php');

// Поддержка dry-run режима: добавьте ?dry-run=1 к URL
$dryRun = isset($_GET['dry-run']) && $_GET['dry-run'] == '1';

if ($dryRun) {
	echo "<h2 style='color: orange;'>🔍 DRY-RUN MODE - Файлы не будут перемещены!</h2>";
}

$files 	= new Files($dryRun);
$db 		= new Db();
$geo 		= new Geo();

$db->connect();
$file_list = $files->getDirContents($config['photos.unsorted']);

$total_files = count($file_list);
$processed = 0;

echo "<p>Найдено файлов: $total_files</p>";
echo "<hr>";

foreach ($file_list as $key => $value) {
	$processed++;
	echo "<p>[$processed/$total_files] Обработка файла...</p>";
	$files->moveImageFile($value, $db, $geo, $config);
	echo "<hr>";
}

echo "<h3 style='color: green;'>✅ Обработка завершена! Обработано файлов: $processed</h3>";
echo "<p>Лог файл: logs/photo-sort.log</p>";

exit;
