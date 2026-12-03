using UnityEngine;

public class Rotate_Elbow : MonoBehaviour
{
    public float rotateSpeed = 25f;
    public float left_lim = -80f;
    public float right_lim = 80f;

    void FixedUpdate()
    {
        Debug.Log("Вращение локтя: " + transform.localRotation.eulerAngles);

        if (Input.GetKey(KeyCode.Alpha5))
        {
            transform.Rotate(Vector3.back * rotateSpeed * Time.fixedDeltaTime, Space.Self);
            var _localRotation = transform.localRotation;
            Vector3 angles = _localRotation.eulerAngles;

            if (angles.z <= (360f + left_lim) && angles.z > right_lim + 1f)
            {
                _localRotation.eulerAngles = new Vector3(angles.x, angles.y, 360f + left_lim);
                transform.localRotation = _localRotation;
            }
        }

        if (Input.GetKey(KeyCode.Alpha6))
        {
            transform.Rotate(Vector3.forward * rotateSpeed * Time.fixedDeltaTime, Space.Self);
            var _localRotation = transform.localRotation;
            Vector3 angles = _localRotation.eulerAngles;

            if (angles.z >= right_lim && angles.z < (360f + left_lim) - 1f)
            {
                _localRotation.eulerAngles = new Vector3(angles.x, angles.y, right_lim);
                transform.localRotation = _localRotation;
            }
        }
    }
}