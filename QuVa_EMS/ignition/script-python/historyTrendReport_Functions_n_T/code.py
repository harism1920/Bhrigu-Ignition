def sampleTempTag():
    """Returns B2_1102_RM_T_01 for report testing"""
    return system.dataset.toDataSet(
        ["tagName", "tagPath", "deviceType", "inst"],
        [["B2_1102_RM_T_01",
          "[JSOQUVBMBSRV01]RM TEMP/B2_1102_RM_T_01/Present_Value",
          "Temp",
          "Temp"]]
    )