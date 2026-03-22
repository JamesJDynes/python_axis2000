import struct
import numpy as np

def _unpack_string(data, offset, length):
    """Helper to unpack a null-terminated string from a byte array."""
    raw_bytes = data[offset : offset + length]
    try:
        # Find the first null byte
        null_pos = raw_bytes.index(b'\x00')
        return raw_bytes[:null_pos].decode('utf-8', errors='ignore')
    except ValueError:
        # No null byte found, return the whole string
        return raw_bytes.decode('utf-8', errors='ignore')

def _unpack_array(data, offset, count, fmt_char, item_size):
    """Helper to unpack an array of numbers."""
    total_bytes = count * item_size
    fmt = f'<{count}{fmt_char}' # Assuming little-endian
    return struct.unpack(fmt, data[offset : offset + total_bytes])

def convert_princeton_header(header_bytes):
    """
    Parses a 4100-byte header from a Princeton Instruments (SPE) file.
    
    Args:
        header_bytes (bytes): A 4100-byte array containing the header data.
        
    Returns:
        dict: A dictionary containing the parsed header fields.
    """
    
    if len(header_bytes) < 4100:
        raise ValueError("Header data must be at least 4100 bytes long.")

    # '<' specifies little-endian byte order.
    # The format characters are:
    # h: short (2 bytes), f: float (4 bytes), d: double (8 bytes),
    # l: long (4 bytes), B: unsigned byte (1 byte)
    
    header = {}
    
    # --- Main Header Fields ---
    header['ControllerVersion'] = struct.unpack('<h', header_bytes[0:2])[0]
    header['LogicOutput'] = struct.unpack('<h', header_bytes[2:4])[0]
    header['AmpHiCapLowNoise'] = struct.unpack('<h', header_bytes[4:6])[0]
    header['xDimDet'] = struct.unpack('<H', header_bytes[6:8])[0] # Unsigned short
    header['mode'] = struct.unpack('<h', header_bytes[8:10])[0]
    header['exp_sec'] = struct.unpack('<f', header_bytes[10:14])[0]
    header['VChipXdim'] = struct.unpack('<h', header_bytes[14:16])[0]
    header['VChipYdim'] = struct.unpack('<h', header_bytes[16:18])[0]
    header['yDimDet'] = struct.unpack('<H', header_bytes[18:20])[0] # Unsigned short
    header['date'] = _unpack_string(header_bytes, 20, 10)
    header['VirtualChipFlag'] = struct.unpack('<h', header_bytes[30:32])[0]
    header['noscan'] = struct.unpack('<h', header_bytes[34:36])[0]
    header['DetTemperature'] = struct.unpack('<f', header_bytes[36:40])[0]
    header['DetType'] = struct.unpack('<h', header_bytes[40:42])[0]
    header['xdim'] = struct.unpack('<H', header_bytes[42:44])[0] # Unsigned short
    header['stdiode'] = struct.unpack('<h', header_bytes[44:46])[0]
    header['DelayTime'] = struct.unpack('<f', header_bytes[46:50])[0]
    header['ShutterControl'] = struct.unpack('<H', header_bytes[50:52])[0]
    header['AbsorbLive'] = struct.unpack('<h', header_bytes[52:54])[0]
    header['AbsorbMode'] = struct.unpack('<H', header_bytes[54:56])[0]
    header['CanDoVirtualChipFlag'] = struct.unpack('<h', header_bytes[56:58])[0]
    header['ThresholdMinLive'] = struct.unpack('<h', header_bytes[58:60])[0]
    header['ThresholdMinVal'] = struct.unpack('<f', header_bytes[60:64])[0]
    header['ThresholdMaxLive'] = struct.unpack('<h', header_bytes[64:66])[0]
    header['ThresholdMaxVal'] = struct.unpack('<f', header_bytes[66:70])[0]
    header['SpecAutoSpectroMode'] = struct.unpack('<h', header_bytes[70:72])[0]
    header['SpecCenterWlNm'] = struct.unpack('<f', header_bytes[72:76])[0]
    header['SpecGlueFlag'] = struct.unpack('<h', header_bytes[76:78])[0]
    header['SpecGlueStartWlNm'] = struct.unpack('<f', header_bytes[78:82])[0]
    header['SpecGlueEndWlNm'] = struct.unpack('<f', header_bytes[82:86])[0]
    header['SpecGlueMinOvrlpNm'] = struct.unpack('<f', header_bytes[86:90])[0]
    header['SpecGlueFinalResNm'] = struct.unpack('<f', header_bytes[90:94])[0]
    header['PulserType'] = struct.unpack('<h', header_bytes[94:96])[0]
    header['CustomChipFlag'] = struct.unpack('<h', header_bytes[96:98])[0]
    header['XPrePixels'] = struct.unpack('<h', header_bytes[98:100])[0]
    header['XPostPixels'] = struct.unpack('<h', header_bytes[100:102])[0]
    header['YPrePixels'] = struct.unpack('<h', header_bytes[102:104])[0]
    header['YPostPixels'] = struct.unpack('<h', header_bytes[104:106])[0]
    header['asynen'] = struct.unpack('<h', header_bytes[106:108])[0]
    header['datatype'] = struct.unpack('<h', header_bytes[108:110])[0]
    header['PulserMode'] = struct.unpack('<h', header_bytes[110:112])[0]
    header['PulserOnChipAccums'] = struct.unpack('<H', header_bytes[112:114])[0]
    header['PulserRepeatExp'] = struct.unpack('<l', header_bytes[114:118])[0]
    header['PulseRepWidth'] = struct.unpack('<f', header_bytes[118:122])[0]
    header['PulseRepDelay'] = struct.unpack('<f', header_bytes[122:126])[0]
    header['PulseSeqStartWidth'] = struct.unpack('<f', header_bytes[126:130])[0]
    header['PulseSeqEndWidth'] = struct.unpack('<f', header_bytes[130:134])[0]
    header['PulseSeqStartDelay'] = struct.unpack('<f', header_bytes[134:138])[0]
    header['PulseSeqEndDelay'] = struct.unpack('<f', header_bytes[138:142])[0]
    header['PulseSeqIncMode'] = struct.unpack('<h', header_bytes[142:144])[0]
    header['PImaxUsed'] = struct.unpack('<h', header_bytes[144:146])[0]
    header['PImaxMode'] = struct.unpack('<h', header_bytes[146:148])[0]
    header['PImaxGain'] = struct.unpack('<h', header_bytes[148:150])[0]
    header['BackGrndApplied'] = struct.unpack('<h', header_bytes[150:152])[0]
    header['PImax2nsBrdUsed'] = struct.unpack('<h', header_bytes[152:154])[0]
    header['minblk'] = struct.unpack('<H', header_bytes[154:156])[0]
    header['numminblk'] = struct.unpack('<H', header_bytes[156:158])[0]
    header['SpecMirrorLocation'] = _unpack_array(header_bytes, 158, 2, 'h', 2)
    header['SpecSlitLocation'] = _unpack_array(header_bytes, 162, 4, 'h', 2)
    header['CustomTimingFlag'] = struct.unpack('<h', header_bytes[170:172])[0]
    header['ExperimentTimeLocal'] = _unpack_string(header_bytes, 172, 7)
    header['ExperimentTimeUTC'] = _unpack_string(header_bytes, 179, 7)
    header['ExposUnits'] = struct.unpack('<h', header_bytes[186:188])[0]
    header['ADCoffset'] = struct.unpack('<H', header_bytes[188:190])[0]
    header['ADCrate'] = struct.unpack('<H', header_bytes[190:192])[0]
    header['ADCtype'] = struct.unpack('<H', header_bytes[192:194])[0]
    header['ADCresolution'] = struct.unpack('<H', header_bytes[194:196])[0]
    header['ADCbitAdjust'] = struct.unpack('<H', header_bytes[196:198])[0]
    header['gain'] = struct.unpack('<H', header_bytes[198:200])[0]
    header['Comments'] = [_unpack_string(header_bytes, 200 + i*80, 80) for i in range(5)]
    header['geometric'] = struct.unpack('<H', header_bytes[600:602])[0]
    header['xlabel'] = _unpack_string(header_bytes, 602, 16)
    header['cleans'] = struct.unpack('<H', header_bytes[618:620])[0]
    header['NumSkpPerCln'] = struct.unpack('<H', header_bytes[620:622])[0]
    header['SpecMirrorPos'] = _unpack_array(header_bytes, 622, 2, 'h', 2)
    header['SpecSlitPos'] = _unpack_array(header_bytes, 626, 4, 'f', 4)
    header['AutoCleansActive'] = struct.unpack('<h', header_bytes[642:644])[0]
    header['UseContCleansInst'] = struct.unpack('<h', header_bytes[644:646])[0]
    header['AbsorbStripNum'] = struct.unpack('<h', header_bytes[646:648])[0]
    header['SpecSlitPosUnits'] = struct.unpack('<h', header_bytes[648:650])[0]
    header['SpecGrooves'] = struct.unpack('<f', header_bytes[650:654])[0]
    header['srccmp'] = struct.unpack('<h', header_bytes[654:656])[0]
    header['ydim'] = struct.unpack('<H', header_bytes[656:658])[0] # Unsigned
    header['scramble'] = struct.unpack('<h', header_bytes[658:660])[0]
    header['ContinuousCleansFlag'] = struct.unpack('<h', header_bytes[660:662])[0]
    header['ExternalTriggerFlag'] = struct.unpack('<h', header_bytes[662:664])[0]
    header['lnoscan'] = struct.unpack('<l', header_bytes[664:668])[0]
    header['lavgexp'] = struct.unpack('<l', header_bytes[668:672])[0]
    header['ReadoutTime'] = struct.unpack('<f', header_bytes[672:676])[0]
    header['TriggeredModeFlag'] = struct.unpack('<h', header_bytes[676:678])[0]
    header['sw_version'] = _unpack_string(header_bytes, 688, 16)
    header['type'] = struct.unpack('<h', header_bytes[704:706])[0]
    header['flatFieldApplied'] = struct.unpack('<h', header_bytes[706:708])[0]
    header['kin_trig_mode'] = struct.unpack('<h', header_bytes[724:726])[0]
    header['dlabel'] = _unpack_string(header_bytes, 726, 16)
    header['PulseFileName'] = _unpack_string(header_bytes, 1178, 120)
    header['AbsorbFileName'] = _unpack_string(header_bytes, 1298, 120)
    header['NumExpRepeats'] = struct.unpack('<l', header_bytes[1418:1422])[0]
    header['NumExpAccums'] = struct.unpack('<l', header_bytes[1422:1426])[0]
    header['YT_Flag'] = struct.unpack('<h', header_bytes[1426:1428])[0]
    header['clkspd_us'] = struct.unpack('<f', header_bytes[1428:1432])[0]
    header['HWaccumFlag'] = struct.unpack('<h', header_bytes[1432:1434])[0]
    header['StoreSync'] = struct.unpack('<h', header_bytes[1434:1436])[0]
    header['BlemishApplied'] = struct.unpack('<h', header_bytes[1436:1438])[0]
    header['CosmicApplied'] = struct.unpack('<h', header_bytes[1438:1440])[0]
    header['CosmicType'] = struct.unpack('<h', header_bytes[1440:1442])[0]
    header['CosmicThreshold'] = struct.unpack('<f', header_bytes[1442:1446])[0]
    header['NumFrames'] = struct.unpack('<l', header_bytes[1446:1450])[0]
    header['MaxIntensity'] = struct.unpack('<f', header_bytes[1450:1454])[0]
    header['MinIntensity'] = struct.unpack('<f', header_bytes[1454:1458])[0]
    header['ylabel'] = _unpack_string(header_bytes, 1458, 16)
    header['ShutterType'] = struct.unpack('<H', header_bytes[1474:1476])[0]
    header['shutterComp'] = struct.unpack('<f', header_bytes[1476:1480])[0]
    header['readoutMode'] = struct.unpack('<H', header_bytes[1480:1482])[0]
    header['WindowSize'] = struct.unpack('<H', header_bytes[1482:1484])[0]
    header['clkspd'] = struct.unpack('<H', header_bytes[1484:1486])[0]
    header['interface_type'] = struct.unpack('<H', header_bytes[1486:1488])[0]
    header['NumROIsInExperiment'] = struct.unpack('<h', header_bytes[1488:1490])[0]
    header['controllerNum'] = struct.unpack('<H', header_bytes[1506:1508])[0]
    header['SWmade'] = struct.unpack('<H', header_bytes[1508:1510])[0]
    header['NumROI'] = struct.unpack('<h', header_bytes[1510:1512])[0]
    # ROI info block (1512-1631) is complex and skipped for now
    header['FlatField'] = _unpack_string(header_bytes, 1632, 120)
    header['background'] = _unpack_string(header_bytes, 1752, 120)
    header['blemish'] = _unpack_string(header_bytes, 1872, 120)
    header['file_header_ver'] = struct.unpack('<f', header_bytes[1992:1996])[0]
    header['WinView_id'] = struct.unpack('<l', header_bytes[2996:3000])[0]
    
    # --- Calibration Data ---
    # This is a complex nested structure. We'll parse it into a sub-dictionary.
    def parse_calib(offset):
        calib = {}
        calib['offset'] = struct.unpack('<d', header_bytes[offset:offset+8])[0]
        calib['factor'] = struct.unpack('<d', header_bytes[offset+8:offset+16])[0]
        calib['current_unit'] = header_bytes[offset+16]
        calib['display_string'] = _unpack_string(header_bytes, offset+18, 40)
        calib['calib_valid'] = header_bytes[offset+98]
        calib['input_unit'] = header_bytes[offset+99]
        calib['polynounit'] = header_bytes[offset+100]
        calib['polynoorder'] = header_bytes[offset+101]
        calib['calib_count'] = header_bytes[offset+102]
        calib['pixel_position'] = _unpack_array(header_bytes, offset+103, 10, 'd', 8)
        calib['calib_value'] = _unpack_array(header_bytes, offset+183, 10, 'd', 8)
        calib['polynocoeff'] = _unpack_array(header_bytes, offset+263, 6, 'd', 8)
        calib['laser_position'] = struct.unpack('<d', header_bytes[offset+311:offset+319])[0]
        calib['user_label'] = _unpack_string(header_bytes, offset+321, 40)
        return calib
        
    header['xcalibration'] = parse_calib(3000)
    header['ycalibration'] = parse_calib(3489)
    
    header['lastvalue'] = struct.unpack('<h', header_bytes[4098:4100])[0]
    
    return header

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing convert_princeton_header ---")
    
    # Create a dummy 4100-byte header filled with zeros
    dummy_header = bytearray(4100)
    
    # Put some known values into the dummy header
    # xdim (offset 42, unsigned short) = 512
    struct.pack_into('<H', dummy_header, 42, 512)
    # exp_sec (offset 10, float) = 1.5
    struct.pack_into('<f', dummy_header, 10, 1.5)
    # date (offset 20, string)
    date_str = b"01Jan2023"
    dummy_header[20:20+len(date_str)] = date_str
    
    # Parse the header
    parsed_header = convert_princeton_header(dummy_header)
    
    # Verify
    print(f"Parsed xdim: {parsed_header['xdim']} (Expected: 512)")
    print(f"Parsed exp_sec: {parsed_header['exp_sec']:.1f} (Expected: 1.5)")
    print(f"Parsed date: {parsed_header['date']} (Expected: 01Jan2023)")
    
    assert parsed_header['xdim'] == 512
    assert np.isclose(parsed_header['exp_sec'], 1.5)
    assert parsed_header['date'] == "01Jan2023"
    
    print("\nTest passed.")
