<?php

class Files {

	public $db, $geo, $config;
	private $logFile = 'logs/photo-sort.log';
	private $dryRun = false;

	public function __construct($dryRun = false) {
		$this->dryRun = $dryRun;
		// Создаем директорию для логов если её нет
		if (!is_dir('logs')) {
			mkdir('logs', 0755, true);
		}
	}

	/**
	 * Логирование ошибок
	 */
	private function logError($message) {
		$timestamp = date('Y-m-d H:i:s');
		$logMessage = "[$timestamp] ERROR: $message\n";
		file_put_contents($this->logFile, $logMessage, FILE_APPEND);
		echo "<span style='color:red'>ERROR: $message</span><br>";
	}

	/**
	 * Логирование информационных сообщений
	 */
	private function logInfo($message) {
		$timestamp = date('Y-m-d H:i:s');
		$logMessage = "[$timestamp] INFO: $message\n";
		file_put_contents($this->logFile, $logMessage, FILE_APPEND);
	}

	/**
	 * Логирование предупреждений
	 */
	private function logWarning($message) {
		$timestamp = date('Y-m-d H:i:s');
		$logMessage = "[$timestamp] WARNING: $message\n";
		file_put_contents($this->logFile, $logMessage, FILE_APPEND);
		echo "<span style='color:orange'>WARNING: $message</span><br>";
	}

	public function getDirContents($dir, &$results = array()){
	    $files = scandir($dir);

	    foreach($files as $key => $value){
	        $path = realpath($dir.DIRECTORY_SEPARATOR.$value);
	        if(!is_dir($path)) {
	            $results[] = $path;
	        } else if($value != "." && $value != "..") {
	            $this->getDirContents($path, $results);
	            $results[] = $path;
	        }
	    }

	    return $results;
	}

	/**
	 * Safely moves file with verification
	 * Uses copy+verify+delete instead of rename to prevent data loss
	 */
	public function moveAndTouch($filename, $full_path, $dt, $is_exif) {

		if ($this->dryRun) {
			$display_path = mb_convert_encoding($full_path, "utf-8", "windows-1251");
			$prefix = $is_exif ? "EXIF" : "NO DATA";
			echo "[DRY-RUN] $prefix - Would move: $filename -> $display_path<br>";
			return true;
		}

		// Проверка существования исходного файла
		if (!file_exists($filename)) {
			$this->logError("Source file does not exist: $filename");
			return false;
		}

		// Получаем размер и хэш исходного файла
		$source_size = filesize($filename);
		$source_hash = md5_file($filename);

		// Пытаемся скопировать файл
		if (!copy($filename, $full_path)) {
			$this->logError("Failed to copy file: $filename to $full_path");
			return false;
		}

		// Проверяем целостность скопированного файла
		$dest_size = filesize($full_path);
		$dest_hash = md5_file($full_path);

		if ($source_size !== $dest_size || $source_hash !== $dest_hash) {
			$this->logError("File integrity check failed for: $filename");
			// Удаляем поврежденную копию
			@unlink($full_path);
			return false;
		}

		// Устанавливаем время модификации
		if (!touch($full_path, $dt->getTimestamp())) {
			$this->logWarning("Failed to set timestamp for: $full_path");
			// Не критичная ошибка, продолжаем
		}

		// Удаляем исходный файл только после успешной проверки
		if (!unlink($filename)) {
			$this->logError("Failed to delete source file: $filename (copy exists at $full_path)");
			// Файл скопирован успешно, но исходник не удален
			// Это не критично - можно удалить вручную
		}

		// Логируем успех
		$display_path = mb_convert_encoding($full_path, "utf-8", "windows-1251");
		$prefix = $is_exif ? "EXIF" : "NO DATA";
		echo "$prefix - $display_path<br>";
		$this->logInfo("Successfully moved: $filename -> $full_path");

		return true;
	}

	/**
	 * Извлекает дату из имени файла
	 * Поддерживаемые форматы:
	 * - IMG_20230915_143022.jpg
	 * - 2023-09-15_14-30-22.jpg
	 * - photo_2023_09_15.jpg
	 * - VID-20230915-WA0001.mp4
	 */
	private function getDateFromFilename($filename) {
		$basename = basename($filename);

		// Паттерн: IMG_20230915_143022 или VID-20230915-WA0001
		if (preg_match('/(\d{4})(\d{2})(\d{2})[_-]?(\d{2})?(\d{2})?(\d{2})?/', $basename, $matches)) {
			$year = $matches[1];
			$month = $matches[2];
			$day = $matches[3];
			$hour = isset($matches[4]) && $matches[4] ? $matches[4] : '00';
			$minute = isset($matches[5]) && $matches[5] ? $matches[5] : '00';
			$second = isset($matches[6]) && $matches[6] ? $matches[6] : '00';

			$dateString = "$year-$month-$day $hour:$minute:$second";
			$dt = DateTime::createFromFormat('Y-m-d H:i:s', $dateString);

			if ($dt && $dt->format('Y') >= 1990 && $dt->format('Y') <= 2100) {
				$this->logInfo("Extracted date from filename: $basename -> $dateString");
				return $dt;
			}
		}

		// Паттерн: 2023-09-15_14-30-22 или 2023_09_15
		if (preg_match('/(\d{4})[_-](\d{2})[_-](\d{2})(?:[_-](\d{2})[_-](\d{2})[_-](\d{2}))?/', $basename, $matches)) {
			$year = $matches[1];
			$month = $matches[2];
			$day = $matches[3];
			$hour = isset($matches[4]) && $matches[4] ? $matches[4] : '00';
			$minute = isset($matches[5]) && $matches[5] ? $matches[5] : '00';
			$second = isset($matches[6]) && $matches[6] ? $matches[6] : '00';

			$dateString = "$year-$month-$day $hour:$minute:$second";
			$dt = DateTime::createFromFormat('Y-m-d H:i:s', $dateString);

			if ($dt && $dt->format('Y') >= 1990 && $dt->format('Y') <= 2100) {
				$this->logInfo("Extracted date from filename: $basename -> $dateString");
				return $dt;
			}
		}

		return null;
	}

	/**
	 * Извлекает дату из EXIF с приоритетом для DateTimeOriginal
	 */
	private function getDateFromExif($exif) {
		// Приоритет 1: DateTimeOriginal (когда фото было сделано)
		if (isset($exif['DateTimeOriginal']) && $exif['DateTimeOriginal']) {
			$dt = DateTime::createFromFormat('Y:m:d H:i:s', $exif['DateTimeOriginal']);
			if ($dt) {
				$this->logInfo("Using EXIF DateTimeOriginal: " . $exif['DateTimeOriginal']);
				return $dt;
			}
		}

		// Приоритет 2: DateTime
		if (isset($exif['DateTime']) && $exif['DateTime']) {
			$dt = DateTime::createFromFormat('Y:m:d H:i:s', $exif['DateTime']);
			if ($dt) {
				$this->logInfo("Using EXIF DateTime: " . $exif['DateTime']);
				return $dt;
			}
		}

		return null;
	}

	public function moveImageFile($filename, $db, $geo, $config) {

		$this->db  		= $db;
		$this->geo 		= $geo;
		$this->config = $config;

		if (is_dir($filename)) {
			echo "It's dir ".$filename."<br>";
			return true;
		}

		$exif 			= @exif_read_data($filename);
		$path_parts = pathinfo($filename);
		unset($suffix);

		$dt = null;
		$is_exif = false;
		$date_source = 'unknown';

		// ============================================================
		// ПРИОРИТЕТ 1: Пытаемся получить дату из EXIF
		// ============================================================
		if (is_array($exif)) {
			$dt = $this->getDateFromExif($exif);
			if ($dt) {
				$is_exif = true;
				$date_source = 'exif';
				$start_path = $this->config['photos.exif'];
				$suffix = $geo->getGeo($exif, $this->db);
			}
		}

		// ============================================================
		// ПРИОРИТЕТ 2: Пытаемся извлечь дату из имени файла
		// ============================================================
		if (!$dt) {
			$dt = $this->getDateFromFilename($filename);
			if ($dt) {
				$date_source = 'filename';
			}
		}

		// ============================================================
		// ПРИОРИТЕТ 3: Используем filemtime как последний fallback
		// ============================================================
		if (!$dt) {
			$dt = new DateTime();
			$dt->setTimestamp(filemtime($filename));
			$date_source = 'filemtime';
		}

		// ============================================================
		// Определяем целевую директорию по типу файла
		// ============================================================
		if (!isset($start_path)) {
			if (
				(strtolower($path_parts['extension'])=='mov') OR
			  (strtolower($path_parts['extension'])=='mp4') OR
			  (strtolower($path_parts['extension'])=='mts') OR
			  (strtolower($path_parts['extension'])=='mpg') OR
			  (strtolower($path_parts['extension'])=='m4v') OR
				(strtolower($path_parts['extension'])=='m2t') OR
				(strtolower($path_parts['extension'])=='vob') OR
				(strtolower($path_parts['extension'])=='lrv') OR
				(strtolower($path_parts['extension'])=='3gp') OR
				(strtolower($path_parts['extension'])=='wav') OR
				(strtolower($path_parts['extension'])=='vob') OR
			  (strtolower($path_parts['extension'])=='avi')
			) {
				$start_path = $this->config['video'];
			} else if (
				($path_parts['extension']=='psd') OR
			  ($path_parts['extension']=='tiff') OR
			  ($path_parts['extension']=='tif')
			) {
				$start_path = $this->config['photos.raw'];
			} else {
				$start_path = $this->config['photos.no.exif'];
			}
		}

		// =================================================
		if (!is_object($dt)) {
			$this->logError("Major problem with date extraction for: $filename");
			echo $filename." - Major problem <br>";
			echo "<pre>";
			print_r($exif);
			return false;
		}
		// =================================================

		$this->logInfo("File: $filename, Date source: $date_source, Date: " . $dt->format('Y-m-d H:i:s'));

		$year = $start_path."\Year".$dt->format('Y');
		if (!is_dir($year) && !$this->dryRun) mkdir($year);

		$month = $year."\\".$dt->format('Y-m-F');
		if (!is_dir($month) && !$this->dryRun) mkdir($month);

		// Если есть география
		// ================================================
		if (isset($suffix) AND $suffix!=NULL) {
			//$suffix = preg_replace( '/[^a-zа-я0-9\,]+/', '-', strtolower($suffix));
			$suffix = mb_convert_encoding($suffix, "windows-1251", "utf-8");
			$path = $month."\\".$dt->format('Y-m-d')."-".$suffix;
			if (!is_dir($path) && !$this->dryRun) mkdir($path);

		} else {
			$path = $month."\\".$dt->format('Y-m-d');
			if (!is_dir($path) && !$this->dryRun) mkdir($path);
		}

		$full_path = $this->getUniqueFilename($filename, $path, $dt, 0);
		$this->moveAndTouch($filename, $full_path, $dt, $is_exif);
		return true;

	}

	public function getUniqueFilename($filename, $path, $dt, $prefix=0) {

		$path_parts = pathinfo($filename);

		$full_path =
			$path."\\".$dt->format('Y-m-d-H-i-s-')
			.str_pad($prefix, 2, '0', STR_PAD_LEFT)
			."."
			.strtolower($path_parts['extension']);

		// Уходим в глубину итераций
		// ==========================
		if (file_exists($full_path)) {

			// Если файлы одинаковые
			// ===============================================
			if (file_exists($filename) AND
					file_exists($full_path) AND
				  (md5_file($filename) == md5_file($full_path))
			) {
				echo "<br><b>".$filename." SAME AS ".$full_path."</b><br>";
				$this->logInfo("Skipping duplicate file: $filename (same as $full_path)");
				// Удаляем оригинал если это дубликат
				if (!$this->dryRun) {
					@unlink($filename);
				}
				return $full_path;

			} else {
				return $this->getUniqueFilename($filename, $path, $dt, $prefix+1);
			}

		// Если файл не существует возвращаем
		// ==========================================================
		} else {
			return $full_path;
		}

	}
}
