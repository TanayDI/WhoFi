#include <WiFi.h>
#include <esp_wifi.h>
#include <esp_system.h>

// ESP32 CSI Callback function
void wifi_csi_rx_cb(void *ctx, wifi_csi_info_t *info) {
  if (!info || !info->buf) {
    return;
  }

  // MAC headers etc are in info->mac
  wifi_pkt_rx_ctrl_t *rx_ctrl = &info->rx_ctrl;
  
  // The CSI data starts at info->buf
  int8_t *csi_data = (int8_t *)info->buf;
  int csi_len = info->len; // Number of bytes in CSI buffer

  // We are mostly interested in the RAW CSI data. 
  // It contains complex numbers (real, imaginary) for each subcarrier.
  // We'll print a header and then the values as a CSV line.
  Serial.print("CSI_DATA");
  Serial.print(",");
  Serial.print(rx_ctrl->rssi); // Signal strength
  for (int i = 0; i < csi_len; i++) {
    Serial.print(",");
    Serial.print(csi_data[i]);
  }
  Serial.println();
}

void setup() {
  Serial.begin(115200);
  delay(1000);
  Serial.println("Starting ESP32 CSI Collector");

  // Initialize WiFi
  WiFi.mode(WIFI_STA);
  WiFi.disconnect(); // Disconnect to allow promiscuous or raw CSI capture if needed
  
  // Configure CSI callback
  wifi_csi_config_t csi_config;
  csi_config.lltf_en = 1;
  csi_config.htltf_en = 1;
  csi_config.stbc_htltf2_en = 1;
  csi_config.ltf_merge_en = 1;
  csi_config.channel_filter_en = 0;
  csi_config.manu_scale = 0;
  csi_config.shift = 0;

  ESP_ERROR_CHECK(esp_wifi_set_csi_config(&csi_config));
  ESP_ERROR_CHECK(esp_wifi_set_csi_rx_cb(wifi_csi_rx_cb, NULL));
  ESP_ERROR_CHECK(esp_wifi_set_csi(true));
  
  // To get CSI reliably, setting promiscuous mode captures frames even if not associated
  // but it's often sufficient to just connect to an AP and ping it, or use promiscuous.
  esp_wifi_set_promiscuous(true);
  
  // Set the Wi-Fi channel (e.g., 1)
  esp_wifi_set_channel(1, WIFI_SECOND_CHAN_NONE);
  
  Serial.println("CSI Capture initialized. Waiting for packets...");
}

void loop() {
  // Prevent Watchdog from triggering
  delay(10);
}
