<?php

class Db {

	public $db;

	public function connect() {
		$this->db = new mysqli("127.0.0.1", "root", "", "geo") or
			die("Connect failed: %s\n". $this->db->error);

		// Устанавливаем charset для безопасности
		$this->db->set_charset("utf8mb4");

		echo "Connected successfully<br>";
		//print_r($this->db);

		return true;
	}

	public function getData($latA, $lonA) {

		// Достаем в массив из БД (с защитой от SQL инъекций)
		// ============================================
		$stmt = $this->db->prepare("SELECT * FROM data
			WHERE CAST(latA AS DECIMAL(15,3)) = CAST(? AS DECIMAL(15,3))
			AND CAST(lonA AS DECIMAL(15,3)) = CAST(? AS DECIMAL(15,3))
			LIMIT 0,1");

		if (!$stmt) {
			error_log("Database prepare error: " . $this->db->error);
			return NULL;
		}

		$stmt->bind_param("dd", $latA, $lonA);
		$stmt->execute();
		$result = $stmt->get_result();

		if ($row = $result->fetch_assoc()) {
			$stmt->close();
			return $row['address'];
		}

		$stmt->close();
		return NULL;
		// ============================================

	}

	public function setData($latA, $lonA, $address, $response) {

		// Записываем данные в БД (с защитой от SQL инъекций)
		// ============================================
		$stmt = $this->db->prepare("
			INSERT INTO `geo`.`data` (`latA`, `lonA`, `address`, `response`)
			VALUES (?, ?, ?, ?)
		");

		if (!$stmt) {
			error_log("Database prepare error: " . $this->db->error);
			return false;
		}

		$stmt->bind_param("ddss", $latA, $lonA, $address, $response);
		$result = $stmt->execute();

		if (!$result) {
			error_log("Database execute error: " . $stmt->error);
		}

		$stmt->close();
		return $result;
		// ============================================

	}

}
