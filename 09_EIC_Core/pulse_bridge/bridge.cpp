/* World A's physiology: Kitware's Pulse engine, driven one line at a time.

   Nothing here models physiology. The program starts Pulse from a saved patient
   state, applies the actions it is given, advances time and reports values.
   One JSON object per line in, one per line out. Numbers and plain strings only.

     {"cmd":"vitals"}
     {"cmd":"advance","seconds":30}
     {"cmd":"bleed","site":"Spleen","kind":"Internal","severity":0.5}   severity 0 stops it
     {"cmd":"stress","severity":0.4}
     {"cmd":"infuse","compound":"Saline","rate_mL_per_min":100,"bag_mL":500}
     {"cmd":"quit"}

   An unknown site, kind, compound or command is an error. There is no default:
   a silent default once made a "vena cava" case bleed from the right leg.
*/
#include <iomanip>
#include <iostream>
#include <map>
#include <memory>
#include <sstream>
#include <stdexcept>
#include <string>

#include "PulseEngine.h"
#include "cdm/engine/SEEventManager.h"
#include "cdm/patient/actions/SEAcuteStress.h"
#include "cdm/patient/actions/SEHemorrhage.h"
#include "cdm/patient/actions/SESubstanceCompoundInfusion.h"
#include "cdm/properties/SEScalar0To1.h"
#include "cdm/properties/SEScalarAmountPerVolume.h"
#include "cdm/properties/SEScalarFrequency.h"
#include "cdm/properties/SEScalarMass.h"
#include "cdm/properties/SEScalarPressure.h"
#include "cdm/properties/SEScalarTime.h"
#include "cdm/properties/SEScalarVolume.h"
#include "cdm/properties/SEScalarVolumePerTime.h"
#include "cdm/substance/SESubstanceCompound.h"
#include "cdm/substance/SESubstanceManager.h"
#include "cdm/system/physiology/SEBloodChemistrySystem.h"
#include "cdm/system/physiology/SECardiovascularSystem.h"
#include "cdm/system/physiology/SERespiratorySystem.h"
#include "cdm/system/physiology/SETissueSystem.h"

static std::string field(const std::string& line, const std::string& key)
{
  const std::string pattern = "\"" + key + "\":";
  size_t at = line.find(pattern);
  if (at == std::string::npos) throw std::invalid_argument("missing " + key);
  size_t start = line.find_first_not_of(' ', at + pattern.size());
  if (start == std::string::npos) throw std::invalid_argument("empty " + key);
  if (line[start] == '"')
    return line.substr(start + 1, line.find('"', start + 1) - start - 1);
  return line.substr(start, line.find_first_of(",}", start) - start);
}

static double number(const std::string& line, const std::string& key)
{
  return std::stod(field(line, key));
}

static eHemorrhage_Compartment site_of(const std::string& name)
{
  static const std::map<std::string, eHemorrhage_Compartment> sites = {
    {"LeftArm", eHemorrhage_Compartment::LeftArm},
    {"RightArm", eHemorrhage_Compartment::RightArm},
    {"LeftLeg", eHemorrhage_Compartment::LeftLeg},
    {"RightLeg", eHemorrhage_Compartment::RightLeg},
    {"Liver", eHemorrhage_Compartment::Liver},
    {"Spleen", eHemorrhage_Compartment::Spleen},
    {"RightKidney", eHemorrhage_Compartment::RightKidney},
    {"SmallIntestine", eHemorrhage_Compartment::SmallIntestine}};
  auto hit = sites.find(name);
  if (hit == sites.end()) throw std::invalid_argument("unknown site " + name);
  return hit->second;
}

static eHemorrhage_Type kind_of(const std::string& name)
{
  if (name == "Internal") return eHemorrhage_Type::Internal;
  if (name == "External") return eHemorrhage_Type::External;
  throw std::invalid_argument("unknown bleed kind " + name);
}

static void vitals(PhysiologyEngine& pe, std::ostream& out)
{
  const SECardiovascularSystem* cv = pe.GetCardiovascularSystem();
  const SEBloodChemistrySystem* bc = pe.GetBloodChemistrySystem();
  const auto active = [&](eEvent e) { return pe.GetEventManager().IsEventActive(e) ? "true" : "false"; };
  out << "{\"ok\":true"
      << ",\"time_s\":" << pe.GetSimulationTime(TimeUnit::s)
      << ",\"heart_rate_per_min\":" << cv->GetHeartRate(FrequencyUnit::Per_min)
      << ",\"map_mmHg\":" << cv->GetMeanArterialPressure(PressureUnit::mmHg)
      << ",\"systolic_mmHg\":" << cv->GetSystolicArterialPressure(PressureUnit::mmHg)
      << ",\"diastolic_mmHg\":" << cv->GetDiastolicArterialPressure(PressureUnit::mmHg)
      << ",\"cardiac_output_mL_per_min\":" << cv->GetCardiacOutput(VolumePerTimeUnit::mL_Per_min)
      << ",\"stroke_volume_mL\":" << cv->GetHeartStrokeVolume(VolumeUnit::mL)
      << ",\"blood_volume_mL\":" << cv->GetBloodVolume(VolumeUnit::mL)
      << ",\"bleed_rate_mL_per_s\":" << cv->GetTotalHemorrhageRate(VolumePerTimeUnit::mL_Per_s)
      << ",\"blood_lost_mL\":" << cv->GetTotalHemorrhagedVolume(VolumeUnit::mL)
      << ",\"hemoglobin_g\":" << bc->GetHemoglobinContent(MassUnit::g)
      << ",\"spo2\":" << bc->GetOxygenSaturation()
      << ",\"arterial_oxygen_mL_per_mL\":" << bc->GetArterialOxygenContent()
      << ",\"base_excess_mmol_per_L\":" << bc->GetBaseExcess(AmountPerVolumeUnit::mmol_Per_L)
      << ",\"respiration_per_min\":" << pe.GetRespiratorySystem()->GetRespirationRate(FrequencyUnit::Per_min)
      << ",\"oxygen_consumption_mL_per_min\":" << pe.GetTissueSystem()->GetOxygenConsumptionRate(VolumePerTimeUnit::mL_Per_min)
      << ",\"irreversible\":" << active(eEvent::IrreversibleState)
      << ",\"cardiac_arrest\":" << active(eEvent::CardiacArrest) << "}";
}

int main(int argc, char** argv)
{
  if (argc != 2)
  {
    std::cerr << "usage: eic_pulse_bridge STATE_FILE" << std::endl;
    return 2;
  }
  std::cout << std::setprecision(10);
  std::unique_ptr<PhysiologyEngine> pe = CreatePulseEngine();
  pe->GetLogger()->LogToConsole(false);
  if (!pe->SerializeFromFile(argv[1]))
  {
    std::cout << "{\"ok\":false,\"error\":\"the saved patient state did not load\"}" << std::endl;
    return 1;
  }
  std::cout << "{\"ok\":true,\"ready\":true}" << std::endl;

  std::string line;
  while (std::getline(std::cin, line))
  {
    try
    {
      const std::string cmd = field(line, "cmd");
      if (cmd == "quit") break;
      if (cmd == "vitals")
      {
        std::ostringstream out;
        out << std::setprecision(10);
        vitals(*pe, out);
        std::cout << out.str() << std::endl;
        continue;
      }
      bool ok = false;
      if (cmd == "advance")
        ok = pe->AdvanceModelTime(number(line, "seconds"), TimeUnit::s);
      else if (cmd == "bleed")
      {
        SEHemorrhage bleed;
        bleed.SetCompartment(site_of(field(line, "site")));
        bleed.SetType(kind_of(field(line, "kind")));
        bleed.GetSeverity().SetValue(number(line, "severity"));
        ok = pe->ProcessAction(bleed);
      }
      else if (cmd == "stress")
      {
        SEAcuteStress stress;
        stress.GetSeverity().SetValue(number(line, "severity"));
        ok = pe->ProcessAction(stress);
      }
      else if (cmd == "infuse")
      {
        const std::string name = field(line, "compound");
        const SESubstanceCompound* compound = pe->GetSubstanceManager().GetCompound(name);
        if (compound == nullptr) throw std::invalid_argument("unknown compound " + name);
        SESubstanceCompoundInfusion infusion(*compound);
        infusion.GetRate().SetValue(number(line, "rate_mL_per_min"), VolumePerTimeUnit::mL_Per_min);
        infusion.GetBagVolume().SetValue(number(line, "bag_mL"), VolumeUnit::mL);
        ok = pe->ProcessAction(infusion);
      }
      else
        throw std::invalid_argument("unknown command " + cmd);
      std::cout << (ok ? "{\"ok\":true}" : "{\"ok\":false,\"error\":\"the engine refused\"}") << std::endl;
    }
    catch (const std::exception& error)
    {
      std::cout << "{\"ok\":false,\"error\":" << std::quoted(error.what()) << "}" << std::endl;
    }
  }
  return 0;
}
